"""Generate the model block of the node requirements (task T-14) and put it at the end of specs/mia/architecture.sysml.

Usage: python3 -I tools/gen_node_requirements_model.py <repository root>
For every REQ-id of specs/mia/nodes/**/requirements.md, and every approved REQ-id of specs/mia/goals/*/requirements.md (a goal keeps
its new requirements there until its merge moves them into the node files; a node file wins over a goal file for the same id): a `requirement def` with the requirement text as doc and its way of verification, a usage,
`satisfy` and `allocate` to the part of its subject, and a `dependency` to its parent. The block lies between two marker lines and is rewritten
on every run; nothing in it is edited by hand (change the requirement files and run this again). The interface ids (IF-...) are already in the model."""
import pathlib
import re
import sys

BEGIN = "// BEGIN GENERATED: node requirements (tools/gen_node_requirements_model.py, task T-14) - do not edit by hand"
END = "// END GENERATED: node requirements"
PART = {"MiaSystem": "mia", "WebFrontEnd": "mia.frontEnd", "WebApplication": "mia.webApp", "GraphApp": "mia.graphApp", "ConversationCore": "mia.conversation",
        "TaskRuntime": "mia.taskRuntime", "VerificationSuite": "mia.verifier", "VoiceSubsystem": "mia.voice", "Observability": "mia.observability",
        "Evaluation": "mia.evaluation", "Persistence": "mia.persistence", "OperationLayer": "mia.operation",
        "ContextGraphBuilder": "mia.contextGraphBuilder",
        "ReviewComparison": "mia.evaluation.reviewComparison", "CoverageJudge": "mia.evaluation.reviewComparison.coverageJudge",
        "PairJudge": "mia.evaluation.reviewComparison.pairJudge",
        "ReviewKeywordStep": "mia.taskRuntime.keywordStep", "SearchStep": "mia.taskRuntime.searchStep", "SnowballStep": "mia.taskRuntime.snowballStep",
        "OrderStep": "mia.taskRuntime.orderStep", "ReadStep": "mia.taskRuntime.readStep", "OpenAlexAccess": "mia.taskRuntime.openAlexAccess",
        "KokoroCore": "mia.kokoro", "KokoroGraphWebPart": "mia.kokoro.graphWeb"}
# Goals may name the subject in glossary words (G-V4.GRAPHAPI.CODE); the model needs the part (D-736 questionnaire, 2026-12-29)
WORDS = {"Workflow management": "TaskRuntime", "Pipeline runner": "TaskRuntime", "Tools and sandbox": "TaskRuntime",
         "API and accounts": "WebApplication", "Graph app": "GraphApp", "Graph tables": "Persistence",
         "BackendGraphApi": "WebApplication"}  # the graph routes, as in REQ-API-020 to 104 (S1b of G-V4.CTXQUALITY)
HOW = {"test": "test", "measurement": "measurement", "inspection": "inspection", "demonstration": "demonstration"}


def usage(rid):
    return re.sub(r"[^a-z0-9]", "", rid.lower()) if re.match(r"(FR|NFR|CON|IF)-\d+$", rid) else "r_" + re.sub(r"[^a-z0-9]", "_", rid.lower())


def camel(title, rid):
    words = re.findall(r"[A-Za-z0-9]+", title)
    name = "".join(w[:1].upper() + w[1:] for w in words)[:60] or "Requirement"
    return re.sub(r"^(\d)", r"R\1", name) + "_" + rid.split("-")[1].title() + rid.split("-")[-1]


def high_level_parents(goal_dir):
    """{HR id: [its parents]} from the goal's high-level-spec.md; empty when the goal has none."""
    path = goal_dir / "high-level-spec.md"
    if not path.exists():
        return {}
    found = {}
    for block in re.split(r"\n(?=### )", path.read_text(encoding="utf-8"))[1:]:
        m = re.match(r"### (HR-\d+)", block)
        parent = re.search(r"^- Parent: (.*)$", block, re.M)
        if m and parent:
            found[m.group(1)] = [p.strip() for p in parent.group(1).split(",") if p.strip()]
    return found


def read(root):
    out = []
    nodes = sorted((root / "specs/mia/nodes").rglob("requirements.md"))
    goals = sorted((root / "specs/mia/goals").glob("*/requirements.md"))
    seen = set()
    for path in nodes + goals:
        for block in re.split(r"\n(?=### )", path.read_text(encoding="utf-8"))[1:]:
            head = block.split("\n")[0]
            if not head.startswith("### REQ-"):
                continue
            rid = head[4:].split(" ")[0]
            if path in goals and (rid in seen or not re.search(r"^- Status: Approved\s*$", block, re.M)):
                continue
            seen.add(rid)
            field = lambda k: (re.search(r"- %s: (.*)" % k, block) or [0, ""])[1].strip()
            methods = [HOW[m.strip().lower()] for m in field("Verification method").split(",") if m.strip().lower() in HOW] or ["test"]
            subject = re.search(r"Subject: ([A-Za-z][A-Za-z ]*?)\s*$", block, re.M) or re.search(r"Subject: (\w+)", block)
            parents = [p.strip() for p in field("Parent").split(",") if p.strip()]
            # HR ids repeat from goal to goal, so an HR parent stands here for its own parents in that goal's high-level spec (D-420);
            # after the merge moved an item into a node file, its goal is the first one its History names
            goal_dir = path.parent if path in goals else None
            named = re.search(r"^- History: (G-[A-Z0-9.]+)\b", block, re.M)
            if goal_dir is None and named and any(p.startswith("HR-") for p in parents):
                goal_dir = root / "specs/mia/goals" / named.group(1)
            if goal_dir is not None:
                hr = high_level_parents(goal_dir)
                parents = list(dict.fromkeys(q for p in parents for q in hr.get(p, [p])))
            out.append(dict(id=head[4:].split(" ")[0], title=head.split(" – ", 1)[1], text=field("Text"), parent=parents,
                            methods=methods, subject=WORDS.get(subject.group(1), subject.group(1)) if subject else "MiaSystem"))
    return out


def block(reqs, known):
    ids = {r["id"] for r in reqs}
    L = [BEGIN, "package MIA_NodeRequirements {", "    private import MIA_Common::*;", "    private import MIA_Architecture::*;", "    private import MIA_Requirements::*;",
         "    private import MIA_AgentView::*;     // subjects that are agent-view steps (G-V4.CTXQUALITY: ReviewComparison, CoverageJudge, PairJudge)", ""]
    names = set()
    for r in reqs:
        name = camel(r["title"], r["id"])
        while name in names:
            name += "x"
        names.add(name)
        r["def"] = name
        how = ", ".join("HowVerified::" + m for m in r["methods"])
        text = re.sub(r"\s+", " ", r["text"]).replace("*/", "* /")
        L += ["    requirement def <'%s'> %s {" % (r["id"], name), "        subject s : %s;" % r["subject"], "        doc /* %s */" % text,
              "        @Trace { :>> verifiedBy = (%s); }" % how, "    }"]
    L.append("")
    for r in reqs:
        L.append("    requirement %s : %s;" % (usage(r["id"]), r["def"]))
    L.append("")
    for r in reqs:
        L.append("    satisfy %s by %s;" % (usage(r["id"]), PART[r["subject"]]))
    for r in reqs:
        if PART[r["subject"]] != "mia":
            L.append("    allocate %s to %s;" % (usage(r["id"]), PART[r["subject"]]))
    L.append("")
    for r in reqs:
        for parent in r["parent"]:
            if parent in ids or parent in known:
                L.append("    dependency from %s to %s;" % (usage(r["id"]), usage(parent)))
    L += ["}", END]
    return "\n".join(L) + "\n"


def main(root):
    root = pathlib.Path(root)
    path = root / "specs/mia/architecture.sysml"
    text = path.read_text(encoding="utf-8")
    if BEGIN in text:
        text = text[:text.index(BEGIN)].rstrip("\n") + "\n"
    known = set(re.findall(r"requirement def <'([A-Z]+-\d+)'>", text))
    reqs = read(root)
    path.write_text(text + "\n" + block(reqs, known), encoding="utf-8")
    print(len(reqs), "node requirements written")


if __name__ == "__main__":
    main(sys.argv[1])
