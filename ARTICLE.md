---
title: "An Open-Source Rust GPU Driver in Early Alpha Runs Gemma 4 Within 5% of NVIDIA's"
published: false
description: "nvdriver is an MIT-licensed Rust kernel driver for NVIDIA GPUs. In early alpha it serves Gemma 4 E2B on a 4 GB laptop GPU at 96% of the speed of NVIDIA's production driver."
tags: gemma, nvidia, rust, llamacpp
cover_image: https://raw.githubusercontent.com/xbill9/nvdriver-gtx1650-gemma4/main/devto-cover.d7c1b195.jpg
---

An open-source GPU driver written in Rust, still in early alpha, already serves Gemma 4 at 96% of the speed of NVIDIA's production driver, with identical output.

The driver is nvdriver (`nvidia_rs.ko`), a clean-room, MIT-licensed Linux kernel driver for NVIDIA GPUs. Its GitHub repository was created on 2026-11-27, 25 days before the first of these tests, and the newest release is v0.4.0. All of the driver's source is public. It loads NVIDIA's GPU firmware and runs NVIDIA's own unmodified CUDA libraries on top.

This article compares it with NVIDIA 620.73.04 on a laptop with a 4 GB GTX 1650 Ti, using the same kernel, the same llama.cpp binaries and the same Gemma 4 E2B files. Prompt reading is level. Generation is about 4% behind, and the likely cause is a power limit about 5 W lower, so there is a clear place to improve.

The raw logs and test scripts are here:

[https://github.com/xbill9/nvdriver-gtx1650-gemma4](https://github.com/xbill9/nvdriver-gtx1650-gemma4)

---

#### What Was Compared?

| | |
| --- | --- |
| Laptop | Lenovo Yoga 9 15IMH5, Intel i7-10750H, 16 GB |
| GPU | GeForce GTX 1650 Ti with Max-Q Design (TU117), 4 GB |
| System | Debian sid, kernel 7.4.0-rc7 built with Rust |
| NVIDIA driver | 620.73.04, open kernel module |
| nvdriver | commit `d1027de` |
| Model | Gemma 4 E2B, exact Q4_0, with its Q4_0 drafter |

The server test sends three fixed prompts at temperature 0, 256 tokens each, and hashes the replies. The llama-bench test runs without the drafter.

---

#### Step 1 — Load the Driver

nvdriver needs NVIDIA's module out of the way. A one-time GRUB entry with `module_blacklist=nvidia,nvidia_drm,nvidia_modeset,nvidia_uvm,nvidia_peermem` does that for a single boot, and the next reboot goes back to NVIDIA's driver.

```bash
sudo insmod src/kernel-open/nvidia_rs.ko pci_target=0000:01:00.0 runtime_engines=1
```

CUDA programs then start through nvdriver's launcher, which shows them its device files under NVIDIA's names:

```bash
sudo python3 src/tools/rmapi_namespace_launcher.py \
  --gpu-node 0=/dev/nvidia-rs-rmapi-gpu0 --bdf 0=0000:01:00.0 -- nvidia-smi
```

A CUDA check over 33,554,432 elements passes on both drivers:

```
PASS 33554432 elements, 0 wrong, 50 kernels in 355.0 ms
```

---

#### Step 2 — Measure Both Drivers

Medians, at default clocks:

| test | NVIDIA 620.73.04 | nvdriver | difference |
| --- | ---: | ---: | ---: |
| llama-bench, 512-token prompt | 1052.4 tok/s | 1055.2 | +0.3% |
| llama-bench, 2048-token prompt | 963.9 tok/s | 966.1 | +0.2% |
| llama-bench, 64-token generation | 80.4 tok/s | 77.1 | -4.1% |
| server, 5898-token prompt | 828 tok/s | 834 | +0.7% |
| **server, generation with drafter** | **100.1 tok/s** | **95.7** | **-4.4%** |

The server generation row covers 6 runs on NVIDIA's driver, from 99.7 to 103.1 tok/s, and 9 on nvdriver, from 92.3 to 97.2. The two ranges do not overlap.

Every one of those 15 runs produced the same text (hash `9efb449f`) and accepted the same 370 of 491 drafted tokens.

---

#### Step 3 — Where Do the 4% Go?

The likely answer is the laptop's power limit. During generation:

| | NVIDIA 620.73.04 | nvdriver |
| --- | ---: | ---: |
| GPU power | 39.2 W | 34.3–34.4 W |
| GPU core clock | 1665 MHz | 1562–1594 MHz |

The core clock is 4 to 6% lower on nvdriver, about the same size as the speed difference. Prompt reading draws less power, 27.1 W on NVIDIA's driver, so it stays under both limits and runs level.

The laptop's BIOS offers the GPU 5 W of extra power. NVIDIA's driver runs above 35 W; nvdriver stays at a 35 W cap. A test patch to nvdriver passes the BIOS request on to the GPU firmware, and the firmware refuses it (status `56`):

```
nvidia_rs 0000:01:00.0: ga10x: pmgr: CONFIGURE_TGP_MODE (enable, status) 1 56 0 0
nvidia_rs 0000:01:00.0: nvidia_rs: SBIOS PSHARESTATUS 0x500001: configurable TGP on (-95)
```

On this GPU nvdriver uses NVIDIA's 580.178.04 firmware, older than the one that ships with 620.73.04. Whether the newer firmware accepts the request is untested.

---

#### 🔎 Tip: llama.cpp Settings Are Worth More Than the Driver

| change, measured on nvdriver | before | after | gain |
| --- | ---: | ---: | ---: |
| build with `GGML_CUDA_FORCE_MMQ=ON`, 512-token prompt | 356.9 tok/s | 1053.8 tok/s | 2.95x |
| `--backend-sampling`, generation | 86.9 tok/s | 90.6 tok/s | 1.04x |

The first one matters on GTX 16-series cards, which have no tensor cores. The same build reads prompts at the same speed on NVIDIA's driver, so both changes are usable without switching drivers.

The server flags used for the comparison were:

```bash
llama-server -m gemma-4-E2B-it-q4_0-exact.gguf -ngl 99 -fa 1 -c 32768 \
  -md gemma-4-E2B-it-qat-assistant-q4_0-exact.gguf --spec-type draft-mtp \
  --spec-draft-n-max 4 --spec-draft-p-min 0.8 --backend-sampling
```

---

#### 🔎 Tip: How Far Can It Be Overclocked?

- 🟢 A core offset of +90 MHz passed 12 rounds of generation, long prompt, memory and CUDA checks in 300 seconds on nvdriver.
- ❌ At +180 MHz llama-server crashed on nvdriver.
- ⚠️ Memory stayed at 5000 MHz on nvdriver with offsets up to +1000.

At +90 MHz NVIDIA's driver reached 102 tok/s and nvdriver stayed at 96.

---

#### What About the Next Kernel?

The comparison used kernel 7.4.0-rc7. NVIDIA 620.73.04 does not build on the 7.5 merge window (`v7.4-20045-ga79543c10b20`), where three interfaces it uses have changed:

| NVIDIA's module calls | in the new kernel |
| --- | --- |
| `dma_buf_map_attachment()`, `dma_buf_unmap_attachment()` | renamed to `dma_buf_map_sgt()`, `dma_buf_unmap_sgt()` |
| `rdmsr()` | removed; the compiler suggests `rdmsrq` |
| `proc_read`, `proc_write` | now `proc_read_buf`, `proc_write_buf` |

As of 2026-12-28 the newest NVIDIA source tag, 621.73.07, uses none of the new names. nvdriver has not been built on that kernel.

---

#### So, Which One?

For daily use on this laptop, NVIDIA's driver is the choice today: it is about 4% faster and needs no launcher.

nvdriver is the one to watch and to contribute to. It is an early alpha that already matches the production driver's output and prompt speed on this GPU, and it can be tried for one boot and removed with a reboot. The room for improvement measured here is:

- the 35 W power cap, against 39 W drawn on NVIDIA's driver
- newer GPU firmware, since this GPU runs on 580.178.04
- CUDA programs that start without the launcher

---

#### Summary

The goal of this article was to see how close an early alpha, open-source Rust GPU driver is to NVIDIA's production driver on a laptop GPU. The key to the comparison was running both on one kernel with the same binaries and hashing the output. The results were:

- 🟢 Output was identical on both drivers in all 15 tuned server runs.
- 🟢 Prompt reading was level, within 1%.
- 🟢 nvdriver is open source under the MIT license, and it reached this in early alpha.
- ⚠️ Generation was 4.4% slower with the drafter and 4.1% slower without it.
- ⚠️ The GPU ran at 34 W instead of 39 W, which is the likely cause.
- ❌ NVIDIA 620.73.04 does not build on the 7.5 merge window kernel.

Scope: one laptop on wall power, one request at a time, short replies. NVIDIA's driver was measured on 2026-12-22, nvdriver on 2026-12-22 and 2026-12-28, in separate boots. The server medians leave out two NVIDIA runs with a background load (99.49 and 99.57 tok/s) and three nvdriver runs with the test patch (95.54 to 96.39 tok/s). The kernel log for the 2026-12-28 nvdriver runs also shows the BIOS power request, refused the same way, with the cap still at 35 W. The NVIDIA llama-bench rows are one invocation each. NVIDIA's power and clock are a single `nvidia-smi` reading, nvdriver's are averages over 77 and 78 samples. With the starting settings (one drafted token, default build) the gap was larger, 7.6%, from runs taken in one session. The power explanation has not been tested by holding both drivers to the same wattage.

The strategy for testing an independent GPU driver against NVIDIA's own was validated with an incremental step by step approach.

---

#### References

- [Logs and scripts for this article](https://github.com/xbill9/nvdriver-gtx1650-gemma4)
- [nvdriver on GitHub](https://github.com/nvdriver/nvdriver)
- [Build a Rust GPU Driver and Serve Gemma 4 on an RTX 3050, Step by Step](https://dev.to/gde/build-a-rust-gpu-driver-and-serve-gemma-4-on-an-rtx-3050-step-by-step-3nbh)
- [llama.cpp](https://github.com/ggml-org/llama.cpp)
- [NVIDIA open GPU kernel modules](https://github.com/NVIDIA/open-gpu-kernel-modules)

Hope you enjoyed it!
