"""Recompute every ratio in the article from the raw logs in evidence/."""
import re, statistics as st
from pathlib import Path
E = Path(__file__).resolve().parent.parent / "evidence"
T = lambda f: next(E.glob(f"*{f}.log")).read_text()
def tuned(f, skip=()):
    return [float(m[1]) for l in T(f).splitlines() if "9efb449f" in l and not any(s in l for s in skip) and (m := re.search(r"([\d.]+) t/s", l))]
def cmp(n, a, b):
    x, y = st.median(a), st.median(b)
    print(f"{n}: stock median {x:.1f} (range {min(a):.1f}-{max(a):.1f}, {len(a)} runs), nvdriver median {y:.1f} (range {min(b):.1f}-{max(b):.1f}, {len(b)} runs), nvdriver/stock {y/x:.3f} = {(y/x-1)*100:+.1f}%")
stock = [float(x) for f in ("212351-stock","212726-stock-oc","215030-uv-stock") for l in T(f).splitlines() if "9efb449f" in l and "+90" not in l and "cap 1700" not in l and "background" not in l for x in re.findall(r"([\d.]+) t/s", l)[:1]]
nv = tuned("211113-pmin") + tuned("222137-nv-latency") + tuned("222801-ctgp", ("patched",)) + tuned("rerun")
cmp("tuned server, tok/s", stock, nv)
def bench(f, build, test):
    out, cur = [], ""
    for l in T(f).splitlines():
        if l.startswith("## "): cur = l
        elif build in cur and re.search(rf"\b{test} \|", l): out.append(float(l.split("|")[-2].split("±")[0]))
    return out
for b, name in (("llama.cpp/build", "default build"), ("llama-build-mmq", "FORCE_MMQ build")):
    for t in ("pp512", "pp2048", "tg64"):
        cmp(f"llama-bench {name} {t}", bench("212533-stock-old", b, t), bench("204335-mmq", b, t) + bench("rerun", b, t))
o = [float(x) for x in re.findall(r"settings: TOTAL 768 tok, ([\d.]+)", T("212533-stock-old"))]
n = [float(x) for f, p in (("201411-gemma", r"TOTAL 768 tok, ([\d.]+)"), ("202112-draftn", r"n=1 temp0: TOTAL 768 tok, ([\d.]+)"), ("202353-oc-mem", r"\+0 .*TOTAL 768 tok, ([\d.]+)"), ("202445-oc-gpc", r"\+0 .*TOTAL 768 tok, ([\d.]+)")) for x in re.findall(p, T(f))]
cmp("server, starting settings, tok/s", o, n)
lp = lambda f, pat=r"= (\d+) t/s": [float(x) for x in re.findall(pat, T(f))]
cmp("5898-token prompt, tok/s", lp("212351-stock") + lp("212726-stock-oc", r"stock \+0: .*= (\d+) t/s"), lp("222801-ctgp", r"original prompt .*= (\d+) t/s") + lp("rerun"))
print(f"tuned/starting settings on nvdriver: {st.median(nv)/st.median(n):.2f}x, on stock: {st.median(stock)/st.median(o):.2f}x")
x, y = (st.median(bench("204335-mmq", k, "pp512")) for k in ("llama.cpp/build", "llama-build-mmq"))
print(f"FORCE_MMQ on nvdriver, pp512: {x:.1f} tok/s to {y:.1f} tok/s, {y/x:.2f}x")
b = [float(x) for x in re.findall(r"base(?:-again)? temp0: TOTAL 768 tok, ([\d.]+)", T("210951-bs"))]; s = float(re.search(r"backend-sampling temp0: TOTAL 768 tok, ([\d.]+)", T("210951-bs"))[1])
print(f"--backend-sampling: {st.mean(b):.1f} to {s:.1f} tok/s, {s/st.mean(b):.2f}x")
w = re.search(r"stock \+0 cap 0 \| gen [\d.]+ t/s @ (\d+), ([\d.]+) W", T("215030-uv-stock")); c = [tuple(map(float, x)) for x in re.findall(r"mean (\d+) MHz, mean ([\d.]+) W", T("222801-ctgp").split("original TOTAL", 1)[1] + T("rerun"))]
for a, p in c: print(f"generation: stock {w[1]} MHz at {float(w[2]):.1f} W, nvdriver {a:.0f} MHz at {p} W; clock ratio {a/float(w[1]):.3f}, power {float(w[2])-p:.1f} W lower")
