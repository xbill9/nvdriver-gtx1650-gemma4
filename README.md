# nvdriver on a GTX 1650 Ti laptop, serving Gemma 4 E2B

> **Moved.** This rig now lives in [`nvdriver-dev/local-llamacpp-1650ti-2b-q4_0`](https://github.com/xbill9/nvdriver-dev/tree/main/local-llamacpp-1650ti-2b-q4_0), with its history. This repository stays online for the pages that link to it.

[nvdriver](https://github.com/nvdriver/nvdriver) (Rust, commit `d1027de`) against NVIDIA 620.73.04 on one Yoga 9 15IMH5.

- [ARTICLE.md](ARTICLE.md): the write-up, [published on dev.to](https://dev.to/gde/an-open-source-rust-gpu-driver-in-early-alpha-runs-gemma-4-within-5-of-nvidias-2e74). `scripts/make_cover.py` draws its cover.
- `evidence/`: raw logs. `evidence/summary.txt` is the output of `scripts/summary.py`, which recomputes the comparisons from them.
- `scripts/`: the test scripts, as run from `~/nvdriver-test` (paths are hard-coded).
