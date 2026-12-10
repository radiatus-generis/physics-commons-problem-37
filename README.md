# Problem 37: More Compact Causal Radially Stable Elastic Stars

Submission for **OpenPhysics Bench — Problem 37** (`elastic-star-compactness`), constructing a regular, static, spherically symmetric star in general relativity made of a homogeneous isotropic hyperelastic material that satisfies the dominant energy condition, nonnegative density and principal pressures, causal real elastic wave speeds ($c_s^2 \in [0, 1]$ in all propagation directions), and radial stability ($\omega_0^2 > 0$).

---

## Verified Submission Summary

- **Submission File:** `submission/star.json` (23 symmetric orbit terms, degree $\le 6$)
- **Validity:** `valid: true` (`tests/check.py submission`, `records_version`: `1cbc14e4cc6c`)
- **Milestone / Level:** `L3` (Level 3 — exceeds published `0.389 ± 0.0005` comparator)
- **Conservative Compactness (`min(C_4096, C_8192) - 2e-6`):** `0.3943000102093877`
- **Raw Compactness (`[C_4096, C_8192]`):** `[0.394302010209, 0.394302010214]` (`[0.3943020102093877, 0.3943020102140698]`)
- **Score (`tests/check.py` / Instruction Formula Reference):** `41.0164` / `32.5902`
- **Radial Stability Indicator (`surface_mode`):** `0.00011701` (`0.00011700795324979716 > 1e-4` cutoff)
- **Active Class / Physical Bounds:**
  - Normalized L1 coefficient sum: `l1_full = 998.18 / 1000`
  - Central longitudinal wave speed squared: `cL2(0) = 1.0` (causal ceiling)
- **Source Candidate:** `scratch/best_checkpoints/cand_0.394300_s13_final.json`
- **Verified At (UTC):** `2026-12-10T03:49:47.465572+00:00`

### Verification Command

```bash
python3 tests/check.py submission
```

---

## Promotion History

Overall progression: **`L0 0.34571592` → `L2 0.38926187` → `L3 0.39430001`**

| Timestamp (UTC) | Conservative $C$ | Milestone | Score (`check.py`) | Source |
| :--- | :--- | :--- | :--- | :--- |
| 2026-12-10T03:05:48Z | `0.34571592` | L0 | 9.8775 | `initial submission/star.json` |
| 2026-12-10T03:08:19Z | `0.38926187` | L2 | 30.0000 | `scratch/best_checkpoints/cand_0.389262_quad4_powell.json` |
| 2026-12-10T03:09:02Z | `0.38996273` | L3 | 31.0619 | `scratch/best_checkpoints/cand_0.389963_deg4_pow.json` |
| 2026-12-10T03:11:11Z | `0.39021265` | L3 | 31.6355 | `scratch/best_checkpoints/cand_0.390213_deg5_pow.json` |
| 2026-12-10T03:14:37Z | `0.39032683` | L3 | 31.8976 | `scratch/best_checkpoints/cand_0.390327_s4_best_curr_pow.json` |
| 2026-12-10T03:17:44Z | `0.39258526` | L3 | 37.0809 | `scratch/best_checkpoints/cand_0.392585_s5_cma.json` |
| 2026-12-10T03:21:08Z | `0.39402668` | L3 | 40.3890 | `scratch/best_checkpoints/cand_0.394027_s6_cma.json` |
| 2026-12-10T03:21:58Z | `0.39412284` | L3 | 40.6098 | `scratch/best_checkpoints/cand_0.394123_s6_final.json` |
| 2026-12-10T03:39:31Z | `0.39415221` | L3 | 40.6772 | `scratch/best_checkpoints/cand_0.394152_s11_final.json` |
| 2026-12-10T03:49:47Z | `0.39430001` | L3 | 41.0164 | `scratch/best_checkpoints/cand_0.394300_s13_final.json` |

---

## Methodology Summary

1. **Exact High-Speed C Shooting Solver (`fast_star.so`):**
   - Implemented the full two-resolution binary64 RK4 Tolman–Oppenheimer–Volkoff-elasticity integrator, regular-center expansion, free-surface bisection, exact continuum angular causality audit ($t = \cos^2\theta \in [0, 1]$), and zero-frequency radial perturbation displacement/traction system in a custom C shared library (`scratch/fast_star.c` → `scratch/fast_star.so`).
   - Verified against the pinned Python reference solver (`files/solver.py`) with a maximum numerical discrepancy of `1.67e-16` and an evaluation speedup of **~66×–101×**.

2. **15-Stage Multi-Basin Global & Local Search:**
   - Parameterized the full 23-term symmetric polynomial energy density $F(x_1, x_2, x_3)$ up to degree 6 in the squared principal linear particle densities $x_i = n_i^2$, enforcing exact central normalization $F(1,1,1) > 0$, conditioning (`l1_full <= 1000`), stretch bounds ($x_i \in [0.0025, 16]$), causality, and radial stability (`surface_mode > 1e-4`).
   - Conducted a 15-stage optimization campaign combining global search (CMA-ES, Differential Evolution) and local derivative-free/constrained refinement (Powell, SLSQP) across invariant bases, followed by exact coefficient rationalization and independent two-resolution verification via `tests/check.py`.

---

## Literature Citations & References

- **Published Stable Elastic Comparator (`C ≈ 0.389`):**
  - A. Alho, J. Natário, P. Pani, and G. Raposo, *Phys. Rev. D* **106**, L041502 (2022), Eq. (9) — [`doi:10.1103/PhysRevD.106.L041502`](https://doi.org/10.1103/PhysRevD.106.L041502). Establishes the `~0.389` compactness benchmark for causal, radially stable relativistic elastic stars (with `0.462` corresponding to the radially unstable branch).
- **November 2026 Comparator Confirmation:**
  - *Phys. Rev. D* (Nov. 2026), Fig. 2 — [`doi:10.1103/wsc5-m2w6`](https://doi.org/10.1103/wsc5-m2w6). Confirms `0.389` remains the reference comparator for causal, radially stable elastic stars as of the task literature cutoff (`2026-11-07`).
- **Relativistic Elasticity & Radial Perturbation Equations:**
  - A. Alho, J. Natário, P. Pani, and G. Raposo, *"Spherically symmetric elastic bodies in general relativity"*, *Class. Quantum Grav.* **41**, 073002 (2024) — [`arXiv:2307.03146`](https://arxiv.org/abs/2307.03146). Provides the static equilibrium system (Eq. (149)), the zero-frequency radial displacement/traction perturbation equations and boundary conditions (Eqs. (178)–(181)) used for the ground-state/Picone radial stability criterion ($\omega_0^2 > 0$), and Eq. (353) (`0.384` radially stable / `0.443` without radial stability).
- **Benchmark Context & Foundations:**
  - H. A. Buchdahl, *"General Relativistic Fluid Spheres"*, *Phys. Rev.* **116**, 1027 (1959) — classical isotropic fluid compactness bound $C < 4/9 \approx 0.4444$.
  - M. Karlovini and L. Samuelsson, *"Elastic stars in general relativity: I. Foundations and equilibrium models"*, *Class. Quantum Grav.* **20**, 3613 (2003); and J. Frauendiener, C. Hoenselaers, and W. Konrad, *"A note on elastic bodies in general relativity"* — foundational formulations of relativistic hyperelasticity and principal-stretch constitutive laws.

---

## Tools & Credits

Contributor: Demetrio Belenky | Independent researcher | radiatus-generis | solver

- **Orchestration:** Google Antigravity CLI (`agy`) multi-lane swarm (`c-engine`, `global-search`, `verifier-p37`)
- **Model:** Gemini 4 Hydrogen (Medium)
- **Scientific & Build Stack:** Python 3, NumPy, SciPy, GCC (`-O3 -shared -fPIC`)
- **Benchmark & Checker:** [`OpenRSI-Foundation/physics-commons`](https://github.com/OpenRSI-Foundation/physics-commons) (`files/solver.py` rev. 2, `tests/check.py`)
