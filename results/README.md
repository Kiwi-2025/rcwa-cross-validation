# Numerical results

The [near-field pilot](nearfield/README.md) and its follow-up provide server evidence
for internal E/H, horizontal interface residuals and independent volume absorption,
with a [grcwa CPU versus torcwa GPU comparison](nearfield/CROSS_FRAMEWORK.md).
The unified `benchmark.json` records this as a second validation domain and adds
per-case `near_field` evidence. The [main benchmark report](../BENCHMARK_REPORT.md)
shows both domains, including ten cases whose near fields remain `NOT_STUDIED`.
Near-field point counts do not extend the 80-point far-field sweep.
The [higher-order follow-up](nearfield/followup/README.md) adds checkpointed
refinement and a separate Li/continuous-Dx reconstruction mode for the metal
grating. Results are reported by numerical mode; the original evidence is retained.

[benchmark.json](benchmark.json) contains the original meent, torcwa, grcwa and Lumerical samples together with SPECTRA-RCWA GPU evidence for all 16 cases and 80 points. All 320 paired power and full comparisons pass the recorded tolerances.

SPECTRA-RCWA 1.6.2 runs used an RTX 3090, complex128, PyTorch 2.8.0+cu126 and CUDA 12.6. The original solver cohort and its environment are preserved. `validation_runs.spectra` records the separate GPU environment. Each sample retains settings, convergence checks, optical outputs and wall time; GPU memory is included where measured.

B02/B05 primary SPECTRA rows use Li factorization. Their original Laurent rows remain under `native_solvers.spectra`, including unresolved convergence limits. B04 includes additional Fourier and slice checks. Figures include all four open-source solvers. There are no pending frameworks in this release.

See the [report](../BENCHMARK_REPORT.md) and [GPU reproduction instructions](../docs/spectra_rcwa.md).
