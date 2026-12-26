"""Consistency checks for specs/mia (no SysML parser is available offline).

Usage: python3 -I tools/check_sysml_model.py <repository root>
Checks bracket balance of every .sysml file, id parity between architecture.sysml and the
high-level spec (FR, NFR, CON; items of later goals may come from specs/mia/goals/*/top-level-spec.md), satisfy/allocate coverage, allocation paths, existence of the code
files named in the model, and that baseline ids cited by the model and the spec exist in
baseline-requirements.md. It does not parse SysML."""
import importlib.util
import re, sys, pathlib

root = pathlib.Path(sys.argv[1])
spec = root / "specs/mia"
arch_path = spec / "architecture.sysml"
files = sorted(spec.glob("**/*.sysml"))
problems = []


def strip(t):
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    t = re.sub(r"//[^\n]*", "", t)
    return re.sub(r'"[^"]*"', '""', t)


# 1. balance
for f in files:
    t = strip(f.read_text())
    for o, c in ("{}", "()", "[]"):
        if t.count(o) != t.count(c):
            problems.append(f"{f.name}: unbalanced {o}{c}: {t.count(o)} vs {t.count(c)}")
    depth = 0
    for i, line in enumerate(t.splitlines(), 1):
        depth += line.count("{") - line.count("}")
        if depth < 0:
            problems.append(f"{f.name}:{i}: negative depth")
            break
    if depth != 0:
        problems.append(f"{f.name}: depth {depth} at end")

arch = arch_path.read_text()
# the node requirements are a generated block (tools/gen_node_requirements_model.py, T-14); it is checked on its own below
GEN_BEGIN = "// BEGIN GENERATED: node requirements"
gen = ""
if GEN_BEGIN in arch:
    arch, gen = arch.split(GEN_BEGIN)[0], arch.split(GEN_BEGIN)[1]

# 2. ids: model vs HLS
hls = (spec / "high-level-spec.md").read_text()
ids_model = set(re.findall(r"requirement def <'((?:FR|NFR|CON)-\d+)'>", arch))
ids_hls = set(re.findall(r"- \*\*((?:FR|NFR)-\d+) ", hls)) | set(re.findall(r"- \*\*(CON-\d)\*\*", hls))
# items of later iterations live in the approved top-level specs of their goals (G-V4 on); the system HLS stays the source for its own ids.
# A model item that only a goal spec names counts as known; its doc must equal one of that goal's sentences (section 6).
goal_text, goal_outcome = {}, set()   # goal_outcome: goal items with an `Outcome:` line, their acceptance criterion (section 7)
for tls in sorted(spec.glob("goals/*/top-level-spec.md")):
    last = None
    for line in tls.read_text(encoding="utf-8").split("\n"):
        m = re.match(r"^- ((?:N?FR)-\d+)(?: \([^)]*\))?: (.*)$", line)
        last = m.group(1) if m and m.group(1) not in ids_hls else (last if line.startswith("  ") else None)
        if m and last:
            goal_text.setdefault(last, set()).add(re.sub(r"\s+", " ", m.group(2).replace("**", "").replace("`", "")).strip())
        elif last and line.strip().startswith("- Outcome:"):
            goal_outcome.add(last)
ids_hls |= ids_model & set(goal_text)
print("model ids:", len(ids_model), "HLS ids:", len(ids_hls))
if ids_model != ids_hls:
    problems.append(f"id mismatch: model-only {sorted(ids_model - ids_hls)} HLS-only {sorted(ids_hls - ids_model)}")

# usages and defs
# interface requirements (IF-nnn, Plan) are defined, used, satisfied and allocated like the others; only the comparison with the HLS ids above leaves them out
defs = dict((i, n) for i, n in re.findall(r"requirement def <'((?:FR|NFR|CON|IF)-\d+)'> (\w+)", arch))
tree = dict(re.findall(r"^\s+requirement (\w+) : (\w+);", arch, flags=re.M))
for n, d in tree.items():
    if d not in defs.values():
        problems.append(f"tree usage {n} has unknown def {d}")
for i, n in defs.items():
    if n not in tree.values():
        problems.append(f"{i} ({n}) has no usage in miaRequirements")

# 3. satisfy / allocate
sat = set(re.findall(r"satisfy (\w+) by mia;", arch))
al = re.findall(r"allocate (\w+) to mia\.(\w+)\.(\w+);", arch)
for n in tree:
    if n not in sat:
        problems.append(f"{n}: no satisfy")
    if not any(a == n for a, _, _ in al):
        problems.append(f"{n}: no allocate")

if gen:
    gdefs = set(re.findall(r"requirement def <'[^']+'> (\w+)", gen))
    gtree = dict(re.findall(r"^\s+requirement (\w+) : (\w+);", gen, flags=re.M))
    gsat = set(re.findall(r"satisfy (\w+) by mia[\w.]*;", gen))
    gal = set(re.findall(r"allocate (\w+) to mia[\w.]*;", gen))
    print("generated node requirements:", len(gdefs))
    for n, d in gtree.items():
        if d not in gdefs:
            problems.append(f"generated usage {n} has unknown def {d}")
        if n not in gsat:
            problems.append(f"generated {n}: no satisfy")
    for d in gdefs - set(gtree.values()):
        problems.append(f"generated def {d} has no usage")

system = arch.split("part def MiaSystem")[1].split("part mia :")[0]
sys_parts = dict(re.findall(r"part (\w+) : (\w+);", system))
subdefs = {}
for m in re.finditer(r"part def (\w+) \{(.*?)\n    \}\n", arch, flags=re.S):
    subdefs[m.group(1)] = set(re.findall(r"^\s{8}part (\w+)", m.group(2), flags=re.M))
for n, sub, leaf in al:
    d = sys_parts.get(sub)
    if d is None:
        problems.append(f"allocate {n}: unknown subsystem {sub}")
    elif leaf not in subdefs.get(d, set()):
        problems.append(f"allocate {n}: {sub}.{leaf} not a part of {d}")
allocated = {(s, l) for _, s, l in al}
for s, d in sys_parts.items():
    for leaf in sorted(subdefs.get(d, ())):
        if (s, leaf) not in allocated:
            print(f"  note: part {s}.{leaf} carries no requirement")

# 4. code files named in the model exist; "MIA-Kokoro:<file>" is a file of the core, looked up where this Python imports it from
# (a Python without the core leaves those to tests/test_core_model_files.py, which the unit step runs)
CORE_PREFIX = "MIA-Kokoro:"
core_spec = importlib.util.find_spec("mia_kokoro")
core = pathlib.Path(core_spec.origin).parent if core_spec and core_spec.origin else None
missing, unchecked = set(), set()
for mod in re.findall(r'"([^"]+\.(?:py|json|md|sh|yaml|html|js)|[^"]+/[^"]*)"', arch):
    if " " in mod or mod.endswith(".schema.json") or mod.startswith("none"):
        continue
    if mod.startswith(CORE_PREFIX) and core is None:
        unchecked.add(mod)
        continue
    found = core / mod.removeprefix(CORE_PREFIX) if mod.startswith(CORE_PREFIX) else root / mod
    if not found.exists():
        missing.add(mod)
if unchecked:
    print(f"  note: {len(unchecked)} files of the core not looked up (this Python has no mia_kokoro)")
if missing:
    problems.append(f"files not found in repo: {sorted(missing)}")

# 5. baseline ids
base = (spec / "baseline-requirements.md").read_text()
base_ids = set(re.findall(r"^\| ([A-Z]{1,2}-\d+) \|", base, flags=re.M))
def expand(tok):
    m = re.fullmatch(r"([A-Z]+)-(\d+)\.\.(?:[A-Z]+-)?(\d+)", tok)
    if m:
        return [f"{m.group(1)}-{k}" for k in range(int(m.group(2)), int(m.group(3)) + 1)]
    return [tok]
cited = set()
for ids in re.findall(r":>> baseline = \(([^)]*)\)", arch):
    cited |= set(re.findall(r'"([^"]+)"', ids))
for br in re.findall(r"\[([A-Z]{1,2}-\d+[^\]]*)\]", hls):
    for tok in re.split(r",\s*", br):
        tok = tok.strip()
        if re.fullmatch(r"[A-Z]{1,2}-\d+(\.\.[A-Z]*-?\d+)?", tok):
            cited |= set(expand(tok))
for b in sorted(cited):
    if b not in base_ids:
        problems.append(f"baseline id {b} not in baseline-requirements.md")

# 6. the doc of each requirement in the model is the sentence of the HLS (the HLS is the source)
def norm(s):
    return re.sub(r"\s+", " ", s.replace("**", "").replace("`", "")).strip()
hls_text = {}
for line in hls.split("\n"):
    m = re.match(r"^- \*\*((?:N?FR)-\d+) [^*]+\*\*(?: \([^)]*\))? \[[^\]]*\] \([^)]*\)\. (.*)$", line)
    if m:
        hls_text[m.group(1)] = norm(m.group(2))
    m = re.match(r"^- \*\*(CON-\d)\*\* (.*)$", line)
    if m:
        hls_text[m.group(1)] = norm(m.group(2))
for rid in sorted(i for i in defs if not i.startswith("IF-")):   # interface requirements have no HLS sentence; their text is in requirements.md
    m = re.search(r"requirement def <'%s'> \w+ \{\s*subject mia : MiaSystem;\s*doc /\*(.*?)\*/" % re.escape(rid), arch, re.S)
    if m and norm(m.group(1)) != hls_text.get(rid) and norm(m.group(1)) not in goal_text.get(rid, ()):
        problems.append(f"{rid}: the doc in architecture.sysml differs from the HLS sentence")

# 7. every requirement is covered by at least one acceptance criterion of section 6 of the HLS
covered = set()
ac_rows = 0
for line in hls.split("\n"):
    m = re.match(r"^\| (AC-\d+) \| .*? \| ([A-Z, 0-9-]+) \| [^|]* \| [^|]* \|\s*$", line)
    if m:
        ac_rows += 1
        covered |= {x.strip() for x in m.group(2).split(",") if x.strip()}
print("acceptance criteria:", ac_rows)
for rid in sorted(ids_hls):
    if rid not in covered and rid not in goal_outcome:
        problems.append(f"{rid}: not covered by any acceptance criterion")
for rid in sorted(covered - ids_hls):
    problems.append(f"acceptance criteria cite unknown requirement {rid}")

print("PROBLEMS:" if problems else "OK")
for p in problems:
    print(" -", p)
sys.exit(1 if problems else 0)
