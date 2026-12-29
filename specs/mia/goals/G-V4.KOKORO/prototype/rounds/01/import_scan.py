"""ast import scan: which root modules the closure of the core seeds reaches (static top-level + in-function imports)."""
import ast, os, sys
root = sys.argv[1]
SEEDS = sys.argv[2].split(",")
mods = {f[:-3] for f in os.listdir(root) if f.endswith(".py")}
def imports(name):
    tree = ast.parse(open(os.path.join(root, name + ".py"), encoding="utf-8").read())
    top, inner = set(), set()
    def visit(node, depth):
        for ch in ast.iter_child_nodes(node):
            d = depth + (1 if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)) else 0)
            got = set()
            if isinstance(ch, ast.Import):
                got = {a.name.split(".")[0] for a in ch.names}
            elif isinstance(ch, ast.ImportFrom):
                if ch.level == 1 and ch.module is None:
                    got = {a.name for a in ch.names}
                elif ch.level == 1:
                    got = {ch.module.split(".")[0]}
                elif ch.level == 0 and ch.module:
                    got = {ch.module.split(".")[0]}
            (inner if d else top).update(got)
            visit(ch, d)
    visit(tree, 0)
    return top, inner
MIA = {"behaviour","persona","skill_digest","digest_score","chat_log","communicator","chat_service","chat_api","chat_ops_api","speak","speech_service","speech_stream","speech_text","voice_effects","voice_lab","voice_lines","moods","expressor","expression_llm","presets_api","preset_store","gesture_store","memory_records","record_tables","skill_record","skill_runs","skill_run_observer","workflow_voice","play_media","pose_model","emotion_map","accounts","accounts_api","api_sessions","internal_auth","first_account","trust_persona_api","items_api","files_api","audio_router","tls_proxy","tailscale_serve","task_registry","task_monitor","extension_loader"}
WEB = {"web_app","graph_api","graph_api_v2"} | {m for m in mods if m.endswith("_api")}
def closure(seeds, inner_too):
    seen, order, stack, via = set(), [], list(seeds), {}
    while stack:
        m = stack.pop()
        if m in seen or m not in mods: continue
        seen.add(m); order.append(m)
        t, i = imports(m)
        for n in (t | i if inner_too else t):
            if n in mods and n not in seen:
                via.setdefault(n, m); stack.append(n)
    return seen, via
for label, inner in (("static", False), ("static+in-function", True)):
    seen, via = closure(SEEDS, inner)
    bad = sorted(seen & (MIA | WEB))
    flask = sorted(m for m in seen if "flask" in imports(m)[0] | imports(m)[1])
    print("%s: closure %d modules; MIA/web modules reached: %s; modules importing flask: %s" % (label, len(seen), bad or "none", flask or "none"))
    for b in bad:
        chain, c = [b], b
        while c in via and c not in SEEDS: c = via[c]; chain.append(c)
        print("   %s <- %s" % (b, " <- ".join(chain[1:])))
