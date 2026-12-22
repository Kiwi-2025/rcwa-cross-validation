# Rayleigh CPU results

Open index.html locally. The first dataset contains new forward CPU calculations at 352 wavelengths across 12 cases. The second reads the existing 80-point benchmark and includes previously published GPU data. The CSV uses fractions for R and T and percentage points for absolute differences.

Lumerical 2025 R2 build 8.34.4175 produced 460 MAT files under .runs/rayleigh, including 108 reciprocal jobs. lumerical.csv indexes the files and lumerical.json retains the diagnostics, including threshold powers. The open-source CPU jobs cover forward incidence only. Default meent and grcwa adapters were used. Differences include different material discretizations. The fixed half-orders (16 in 1D and 3 per axis in 2D), 512 grid and 16 slices in B04 are diagnostic settings. No convergence sweep was performed. Of the 352 samples, 280 extend beyond the original wavelength ranges using fixed material constants.

The overview weights R and T and both polarizations equally per point. Each PNG pair uses the first published point or the sample 0.001 nm below the lowest selected cutoff. The interactive page covers all points.

With the project installed, run from the repository root. Use a fresh output tree when changing inputs. The scripts reuse existing MAT and CPU results.

```
python -m rcwa_cv.validation.rayleigh --case all
python scripts/run_lumerical_rayleigh.py
python scripts/rayleigh_cpu.py
python scripts/export_lum.py
python scripts/solver_bars.py
python scripts/render_bars.py
python scripts/rayleigh_overview.py
```

## Chart collection

[Download all 864 charts](all_points.zip) or open [the offline viewer](index.html) after downloading it. The archive stores 704 Rayleigh and 160 published R/T panels. Point indices are zero-based within each case, in the same order as the viewer. The [published](published) and [Rayleigh](rayleigh) directories show one pair per case. Empty slots mean the GPU job has not run. Only measured values enter the range and error statistics.

![Five-solver benchmark](published/B01_s.png)
![B02 near cutoff](rayleigh/B02_p.png)
![Mean absolute differences](overview.png)

## Targeted CPU refinement

[Full results](refinement.csv) include the maximum absolute gap over Rs, Rp, Ts and Tp against Lumerical at each matching setting, in percentage points. The 16 configurations cover five selected wavelengths. The two reciprocity columns are separate dimensionless B02 runs at 524 nm. All calculations used CPU backends.

![Order and material operator controls](refinement.png)

| Case | Wavelength (nm) | Observation |
|---|---:|---|
| B02 | 524.999 | As half-order rises from 16 to 32 to 48, the native meent gap falls from 5.146 to 2.057 to 1.254 pp. |
| B05 | 300.1 | The same sequence gives 7.349, 2.760 and 1.643 pp. Fixed metal permittivity is extrapolated. |
| B04 | 750.001 | At order 32 and grid 512, raising slices from 16 to 32 reduces the grcwa gap from 0.002541 to 0.000534 pp. Grid 1024 reduces it to 0.000344 pp. |
| B06 | 1188.131464 | The native meent gap stays near 0.000170 pp at orders 16, 32 and 48. |
| C02 | 601 | The native meent gap falls from 0.149 to 0.090 to 0.0645 pp at orders 3, 5 and 7 per axis. |

On B02 and B05, the direct discrete Fourier operator in meent agrees with Lumerical within 3e-10 pp across the tested orders. The grcwa Li control tracks native meent more closely. Both the material operator and truncation affect this comparison. Lumerical itself changes with order, so close agreement at fixed settings does not establish convergence. At 524 nm, the B02 p-polarized reciprocal order residual falls from 1.78e-4 to 1.20e-5 between orders 16 and 48.

To reproduce the focused tests and plot, run the following after the initial suite.

```
python scripts/refine_rayleigh.py
python scripts/plot_refinement.py
```
