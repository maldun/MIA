import json, sys, urllib.request
def call(model, think):
    body = {"model": model, "stream": False, "options": {"num_ctx": 8192, "temperature": 0, "seed": 7},
            "messages": [{"role": "user", "content": "Erkläre in drei Sätzen, was eine Lagrange-Funktion bei der restringierten Optimierung ist, und nenne die KKT-Bedingungen."}]}
    if think is not None: body["think"] = think
    req = urllib.request.Request("http://localhost:11434/api/chat", json.dumps(body).encode(), {"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=300))
    ps = json.load(urllib.request.urlopen("http://localhost:11434/api/ps"))["models"]
    m = [x for x in ps if x["name"].startswith(model.split(":")[0])]
    vram = round(m[0]["size_vram"]/1e9, 1) if m else None; tot = round(m[0]["size"]/1e9, 1) if m else None
    tps = r["eval_count"]/(r["eval_duration"]/1e9)
    print(f"--- {model} think={think}: {r['eval_count']} tok, {tps:.1f} tok/s, load {r['load_duration']/1e9:.1f}s, in VRAM {vram} of {tot} GB")
    print("thinking chars:", len(r["message"].get("thinking") or ""), "| answer:", r["message"]["content"][:420].replace("\n"," "))
call("gpt-oss:20b", "low")
call("gpt-oss:20b", False)
call("gemma4:26b", False)
