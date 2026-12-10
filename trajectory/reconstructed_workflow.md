# Reconstructed workflow — Problem 37 (`elastic-star-compactness`)

> **IMPORTANT — this is NOT the original agent trajectory.**
> The original `agy` (Antigravity CLI) session transcript for this work was **not preserved** across ephemeral environments, and no copy exists on the machine used to prepare this submission. This document is a *reconstruction* assembled after the fact from artifacts that survived: the stage scripts `scratch/search_stage1..15_*.py` (and `search_lib.py`, `fast_eval.py`, `invariant_basis.py`, `verify_rationalize.py`), the C kernel `scratch/fast_star.c`, the checkpoint directory `scratch/best_checkpoints/` (163 candidate files), file modification times, and `verify_log.jsonl` (sanitized copy in this directory). It contains **no** agent reasoning, prompts or tool-call records; none have been invented. Nothing from `task_pkg/solution/` is included.

## Provenance
- The work was done human-in-the-loop with AI coding agents: Google Antigravity CLI (`agy`) multi-lane swarm (lanes `c-engine`, `global-search`, `verifier-p37`) using Gemini 4 Hydrogen (Medium).
- Timeline derived from file mtimes (UTC, 2026-12-10): verification helper 03:05 → C kernel 03:06 → stage scripts 03:07 … 03:53 → final verified candidate 03:49:47.
- `submission/star.json` is unchanged by this commit (SHA-256 `69952df30b7d3e920cd153ad4eb989c8753478bad3bab99182d2aa79d531723d`; last modified in commit `957dd1c`).

## Components
1. **C kernel** `scratch/fast_star.c` (built as `gcc -O3 -march=native -shared -fPIC -Wall -Wextra -o scratch/fast_star.so scratch/fast_star.c -lm`): binary64 reimplementation of `files/solver.py` / `tests/check.py` logic (two-resolution RK4 TOV-elasticity shooting, regular-centre expansion, free-surface bisection, angular causality audit, zero-frequency radial perturbation system, enumerated failure codes). Per the submission notes it agrees with the Python reference to ~1.67e-16 with a ~66x–101x speedup. The C source in the repo is the final version; intermediate compile iterations were not preserved.
2. **Python bindings** `scratch/fast_eval.py`, `scratch/bench_fast_star.py` (benchmark), `scratch/search_lib.py` (shared objective/barriers), `scratch/invariant_basis.py` (decoupled (p_c, cL2, cT2, d1/d2/d3) basis).
3. **Verification** `scratch/verify_rationalize.py` (exact coefficient rationalization) and `python3 tests/check.py submission`; results in `verify_log.jsonl`.

## Search stages (from the docstring of each script)
| Script | Stated purpose |
| :--- | :--- |
| `search_stage1_quad.py` | Stage 1: Reproduce L2 (~0.389) quadratic/deg3 anchor and push toward L3 using fast_star.so. |
| `search_stage2_deg6.py` | Stage 2: Progressive degree 4 -> 5 -> 6 optimization with scaled coordinates and smooth barriers. |
| `search_stage3_inv.py` | Stage 3: Global basin discovery + CMA-ES + Powell in the decoupled (p_c, cL2, cT2, d1/d2/d3) basis. |
| `search_stage4_global.py` | Stage 4: Smart basin discovery across (p_c, cL2, cT2) + fluid-shear + scaled CMA-ES & Powell. |
| `search_stage5_slsqp_cma.py` | Stage 5: Parallel SLSQP (gradient-based constrained manifold following) + 600-gen soft-barrier CMA-ES. |
| `search_stage6_long_cma.py` | Stage 6: 1500-gen soft-barrier CMA-ES riding the constraint manifold from best checkpoint. |
| `search_stage7_multibasin.py` | Stage 7: Multi-basin 500-1000 gen soft-barrier CMA-ES across distinct physical branches + 0.394123 push. |
| `search_stage8_push.py` | Stage 8: Focused 2000-gen soft-barrier CMA-ES + Powell/Nelder-Mead push from 0.394123. |
| `search_stage9_physical.py` | Stage 9: 8-parameter physical hyperelastic law F(n, I1_bar, I2_bar) Taylor-expanded to deg 6 + CMA-ES. |
| `search_stage9b_phys22d.py` | Stage 9B: 300-gen physical law F(n, I1_bar, I2_bar) + 600-gen 22D CMA-ES refinement. |
| `search_stage10_de_highpc.py` | Stage 10: High-p_c basins (p_c=0.50, 0.70) + high-precision (n_grid=1024) push from 0.394123. |
| `search_stage11_push1024.py` | Stage 11: Direct 1200-gen soft-barrier CMA-ES + Nelder-Mead/Powell push from 0.394123. |
| `search_stage12_de.py` | Stage 12: Parallel Differential Evolution across wide 22D box for global basin discovery. |
| `search_stage13_4000gen.py` | Stage 13: Continuous 3000-gen soft-barrier CMA-ES from 0.394152 (preserving learned C). |
| `search_stage14_branches.py` | Stage 14: Multi-branch 22D CMA-ES from 3 genuinely distinct physical regimes. |
| `search_stage15_massive_scan.py` | Stage 15: Massive 20,000-law random degree-6 validity scan + multi-cluster CMA-ES. |

Stages 1–6 produced all checkpoints up to 0.394123; stage 11 gave 0.394152; stage 13 gave the final 0.394300. Stages 7–10, 12, 14 and 15 left no promoted candidate (the checkpoint directory contains no files tagged with those stages), i.e. they appear to be exploratory/negative-result searches. This is an inference from the checkpoint file names, not from a log.

## Promotion history (from `verify_log.jsonl`)
| Candidate | Milestone | Conservative C | Score | Terms |
| :--- | :--- | :--- | :--- | :--- |
| `test_cand_init.json` | L0 | 0.3457159177 | 9.8775 | 2 |
| `cand_0.389262_quad4_powell.json` | L2 | 0.3892618725 | 30.0 | 4 |
| `cand_0.389963_deg4_pow.json` | L3 | 0.3899627283 | 31.0619 | 11 |
| `cand_0.390213_deg5_pow.json` | L3 | 0.3902126527 | 31.6355 | 16 |
| `cand_0.390327_s4_best_curr_pow.json` | L3 | 0.3903268272 | 31.8976 | 23 |
| `cand_0.392585_s5_cma.json` | L3 | 0.3925852590 | 37.0809 | 23 |
| `cand_0.394027_s6_cma.json` | L3 | 0.3940266784 | 40.389 | 23 |
| `cand_0.394123_s6_final.json` | L3 | 0.3941228429 | 40.6098 | 23 |
| `cand_0.394152_s11_final.json` | L3 | 0.3941522117 | 40.6772 | 23 |
| `cand_0.394300_s13_final.json` | L3 | 0.3943000102 | 41.0164 | 23 |

Final: `cand_0.394300_s13_final.json` → conservative C = 0.3943000102093877, score 41.0164, `valid = true`, radial stability indicator 1.17e-4 (> 1e-4), `records_version` 1cbc14e4cc6c. Anyone can reproduce with `python3 tests/check.py submission`.

## Known gaps
- No agent reasoning, planning, prompts, or tool-call sequence is available.
- Intermediate edits/compiles of `fast_star.c` and the exact order of stage executions (beyond mtimes) are not recorded.
- Maintainers: if an original transcript is mandatory, please say so; we will state that it is unavailable.
