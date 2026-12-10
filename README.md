# Causal Radial-Stable Hyperelastic Star Submission

## Current Best Verified Submission

- **File:** `submission/star.json` (23 orbit terms)
- **Conservative Compactness (`min(C_4096, C_8192) - 2e-6`):** `0.394300010209`
- **Raw Compactness (`[C_4096, C_8192]`):** `[0.394302010209, 0.394302010214]`
- **Checker Milestone / Score (`tests/check.py`):** `L3` / `41.0164`
- **Instruction Formula Reference:** `L3` / `32.5902`
- **Radial Stability Indicator (`min surface_mode`):** `0.00011701`
- **Checker Elapsed:** `17.783s`
- **Source Candidate:** `scratch/best_checkpoints/cand_0.394300_s13_final.json`
- **Verified At (UTC):** `2026-12-10T03:49:47.465572+00:00`

## Verification Command

```bash
python3 tests/check.py submission
```

## Promotion History

| Timestamp (UTC) | Conservative C | Milestone | Score | Source |
| :--- | :--- | :--- | :--- | :--- |
| 2026-12-10T03:05:48.393387+00:00 | `0.34571592` | L0 | 9.8775 | `initial submission/star.json` |
| 2026-12-10T03:08:19.802901+00:00 | `0.38926187` | L2 | 30.0000 | `scratch/best_checkpoints/cand_0.389262_quad4_powell.json` |
| 2026-12-10T03:09:02.177698+00:00 | `0.38996273` | L3 | 31.0619 | `scratch/best_checkpoints/cand_0.389963_deg4_pow.json` |
| 2026-12-10T03:11:11.383633+00:00 | `0.39021265` | L3 | 31.6355 | `scratch/best_checkpoints/cand_0.390213_deg5_pow.json` |
| 2026-12-10T03:14:37.714048+00:00 | `0.39032683` | L3 | 31.8976 | `scratch/best_checkpoints/cand_0.390327_s4_best_curr_pow.json` |
| 2026-12-10T03:17:44.516052+00:00 | `0.39258526` | L3 | 37.0809 | `scratch/best_checkpoints/cand_0.392585_s5_cma.json` |
| 2026-12-10T03:21:08.680226+00:00 | `0.39402668` | L3 | 40.3890 | `scratch/best_checkpoints/cand_0.394027_s6_cma.json` |
| 2026-12-10T03:21:58.564748+00:00 | `0.39412284` | L3 | 40.6098 | `scratch/best_checkpoints/cand_0.394123_s6_final.json` |
| 2026-12-10T03:39:31.234185+00:00 | `0.39415221` | L3 | 40.6772 | `scratch/best_checkpoints/cand_0.394152_s11_final.json` |
| 2026-12-10T03:49:47.465572+00:00 | `0.39430001` | L3 | 41.0164 | `scratch/best_checkpoints/cand_0.394300_s13_final.json` |
