import json, sys, time, urllib.request
url, mode = sys.argv[1], sys.argv[2]
PROMPT = ("Explain in about 150 words how a mixture-of-experts language model routes tokens to experts, "
          "and why that makes it cheaper to run than a dense model of the same total size.")
def post(path, body):
    r = urllib.request.Request(url + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    t = time.time(); d = json.load(urllib.request.urlopen(r, timeout=900)); return d, time.time() - t
for i in range(3):
    if mode == "llama":
        d, w = post("/v1/chat/completions", {"messages": [{"role": "user", "content": PROMPT}], "max_tokens": 200, "temperature": 0, "seed": 1, "cache_prompt": False})
        t = d["timings"]; print(f"run{i} gen {t['predicted_per_second']:.1f} tok/s ({t['predicted_n']} tok)  prompt {t['prompt_per_second']:.1f} tok/s ({t['prompt_n']} tok)  wall {w:.1f}s")
    else:
        d, w = post("/api/chat", {"model": sys.argv[3], "messages": [{"role": "user", "content": PROMPT}], "stream": False, "keep_alive": "5m", "options": {"num_ctx": 4096, "num_predict": 200, "temperature": 0, "seed": 1}})
        print(f"run{i} gen {d['eval_count']/d['eval_duration']*1e9:.1f} tok/s ({d['eval_count']} tok)  prompt {d['prompt_eval_count']/max(d['prompt_eval_duration'],1)*1e9:.1f} tok/s ({d['prompt_eval_count']} tok)  load {d['load_duration']/1e9:.1f}s  wall {w:.1f}s")
