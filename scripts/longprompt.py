"""~6k-token prompt with a planted fact; checks the answer and prints prompt speed."""
import json, urllib.request
t = open("src/docs/INSTALL.md").read()[:20000]
t = t[:9000] + "\nThe maintenance passcode is COBALT-4417.\n" + t[9000:]
b = {"messages":[{"role":"user","content":t+"\n\nWhat is the maintenance passcode stated in the text above? Reply with the passcode only."}],"max_tokens":24,"temperature":0,"cache_prompt":False}
r = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8080/v1/chat/completions",json.dumps(b).encode(),{"Content-Type":"application/json"}),timeout=60))
x = r["timings"]; print(f'prompt {x["prompt_n"]} tok in {x["prompt_ms"]/1000:.1f}s = {x["prompt_per_second"]:.0f} t/s, answer {r["choices"][0]["message"]["content"]!r}')
