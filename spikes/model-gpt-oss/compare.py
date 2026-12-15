"""model comparison for the context builder (spike/model-gpt-oss): the same excerpt, the builder's own pipeline, only the model behind MP-light changes"""
import json, sys, time
sys.path.insert(0, "/home/maldun/prog/Python/MIA/.claude/worktrees/model-gpt-oss")
import context_builder as cb
import ollama
MODEL, THINK, TAG = sys.argv[1], sys.argv[2], sys.argv[3]
think = False if THINK == "off" else THINK
class Chat:
    def __init__(self): self.c = ollama.Client(host="http://localhost:11434", timeout=900); self.calls = 0
    def chat(self, messages, schema=None, model="MP-light", options=None):
        o = {k: v for k, v in (options or {}).items() if k != "think"}
        self.calls += 1
        r = self.c.chat(model=MODEL, messages=messages, format=schema, stream=False, options={**o, "seed": 7}, think=think)
        return {"message": r["message"]["content"], "model": model}
for doc in ("la1", "nlo"):
    text = open(f"{doc}.txt", encoding="utf-8").read()
    chat = Chat(); t = time.time()
    try:
        rec = cb.build(doc + ".txt", text.encode(), chat, "light", settings={"seconds_limit": 3600})
        json.dump(rec, open(f"rec_{TAG}_{doc}.json", "w"), ensure_ascii=False, indent=1, default=str)
        p = rec.get("proposals", [])
        print(f"{TAG} {doc}: {len(p)} proposals, {chat.calls} calls, {time.time()-t:.0f}s, keys={sorted(rec)[:12]}", flush=True)
    except Exception as e:
        print(f"{TAG} {doc}: FAILED {type(e).__name__} {str(e)[:200]}", flush=True)
