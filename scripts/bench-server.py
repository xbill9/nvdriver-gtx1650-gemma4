"""Fixed prompts against a running llama-server; prints its own timings. arg: extra JSON fields."""
import hashlib, json, sys, urllib.request
extra = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
P = ["Write a Python function that parses an ISO 8601 date string without libraries, then explain it.",
     "Explain how a GPU driver talks to the hardware, in four paragraphs.",
     "What is the capital of Australia? Then list ten of its landmarks with one sentence each."]
tn = tms = dn = da = 0; H = hashlib.sha256()
for i, p in enumerate([P[0]] + P):
    b = {"messages": [{"role": "user", "content": p}], "max_tokens": 256, "temperature": 0, "seed": 1, "cache_prompt": False, **extra}
    r = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions", json.dumps(b).encode(), {"Content-Type": "application/json"}), timeout=60))
    t = r["timings"]
    if i == 0: continue  # warm-up
    H.update(r["choices"][0]["message"]["content"].encode())
    tn += t["predicted_n"]; tms += t["predicted_ms"]; dn += t.get("draft_n", 0); da += t.get("draft_n_accepted", 0)
    print(f'{t["predicted_n"]} tok {t["predicted_per_second"]:.2f} t/s, drafted {t.get("draft_n",0)} accepted {t.get("draft_n_accepted",0)} | {r["choices"][0]["message"]["content"][:110]!r}')
print(f"TOTAL {tn} tok, {tn/tms*1000:.2f} t/s, drafts accepted {da}/{dn}" + (f" = {100*da/dn:.1f}%" if dn else "") + f" text {H.hexdigest()[:8]}")
