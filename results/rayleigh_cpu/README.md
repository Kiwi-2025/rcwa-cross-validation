# Rayleigh data and chart guide

[Observations](../../BENCHMARK_REPORT.md#3-rayleigh-observations) · [Convergence analysis](../../BENCHMARK_REPORT.md#4-convergence-analysis) · [Sampling method](../../docs/rayleigh.md)

## Choose a file

| File | Contents |
| --- | --- |
| [Offline viewer](index.html) | Download and open locally. Switch between the CPU sweep and the earlier five-solver benchmark. |
| [All charts](all_points.zip) | 864 PNG files indexed from zero within each case. [Far-field previews](published/) use point 0. [Rayleigh previews](rayleigh/) use point 3, 0.001 nm below the lowest selected cutoff. |
| [Comparison CSV](comparison.csv) | Forward R and T as fractions. Absolute differences from Lumerical are in percentage points. The source column distinguishes the studies. |
| [Case means](overview.csv) · [Chart](overview.png) | Equal weights for s, p, R and T across the forward sweep. |
| [Lumerical job index](lumerical.csv) · [Diagnostics](lumerical.json) | 460 jobs including 108 reverse runs, threshold powers and physical checks. MAT files remain local. |
| [Refinement CSV](refinement.csv) · [Chart](refinement.png) | 16 settings at five selected wavelengths. The last two columns report a separate reciprocal test at 524 nm. |

## Reproduce the CPU sweep

The saved run used Lumerical 2025 R2 build 8.34.4175 and the default meent and grcwa CPU adapters. Configure LUMAPI_PATH and install the project. Use a clean checkout for new settings because existing MAT and CPU files are reused. The scripts below write to the default directories.

```
python -m rcwa_cv.validation.rayleigh --case all
python scripts/run_lumerical_rayleigh.py
python scripts/rayleigh_cpu.py
python scripts/export_lum.py
python scripts/solver_bars.py
python scripts/render_bars.py
python scripts/rayleigh_overview.py
```

## Reproduce the targeted checks

```
python scripts/refine_rayleigh.py
python scripts/plot_refinement.py
```

Rebuild the report with `rcwa-cv report --published` after updating the exports. The optional SPECTRA workflow is documented [separately](../../docs/rayleigh.md#optional-spectra-comparison).
