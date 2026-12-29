# nvdriver on a GTX 1650 Ti laptop, serving Gemma 4 E2B

[nvdriver](https://github.com/nvdriver/nvdriver) (Rust, commit `d1027de`) against NVIDIA 620.73.04 on one Yoga 9 15IMH5.

- [ARTICLE.md](ARTICLE.md): the write-up, unpublished draft. `scripts/make_cover.py` draws its cover.
- `evidence/`: raw logs. `evidence/summary.txt` is the output of `scripts/summary.py`, which recomputes the comparisons from them.
- `scripts/`: the test scripts, as run from `~/nvdriver-test` (paths are hard-coded).
