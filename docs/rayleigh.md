# Rayleigh diagnostics for periodic structures

[Observed values](../BENCHMARK_REPORT.md#3-rayleigh-observations) · [Published CPU workflow](../results/rayleigh_cpu/README.md) · [Targeted refinements](../BENCHMARK_REPORT.md#4-convergence-analysis)

The published CPU sweep uses meent, grcwa and Lumerical. The SPECTRA commands below are for a separate follow-up. No GPU cutoff results are included.

This suite extends the published wavelength ranges using the fixed permittivities in the case files. It probes numerical behavior near channel cutoffs. Outside the original ranges, especially for the B05 metal model, these samples cannot establish the spectral response of a real material. The planar A cases have no patterned diffraction orders.

## Prepare inputs

With the project installed, choose one command from the repository root. None of these commands starts a solver.

```powershell
python -m rcwa_cv.validation.rayleigh
python -m rcwa_cv.validation.rayleigh --case B03
python -m rcwa_cv.validation.rayleigh --case all
```

The default remains B01 in `.runs/rayleigh/`. Other cases use subdirectories such as `.runs/rayleigh/C02/`. Each folder contains a plan.json and standalone LSF files. Scripts clear the current layout and use absolute MAT paths. Run in an empty FDTD document and regenerate after moving folders.

| Case | Geometry or incidence | Cutoff groups | Forward points | Reverse jobs |
|---|---|---:|---:|---:|
| B01 | Binary dielectric | 3 | 24 | 36 |
| B02 | High contrast | 3 | 24 | 36 |
| B03 | Conical, θ = 30°, φ = 45° | 6 | 48 | 0 |
| B04 | Trapezoidal, 16 slices by default | 3 | 24 | 36 |
| B05 | Absorbing wire grid | 3 | 24 | 0 |
| B06 | Volume grating, θ = 12° | 4 | 32 | 0 |
| C01 | Perforated absorbing film | 4 | 32 | 0 |
| C02 | Suspended perforated slab | 2 | 16 | 0 |
| C03 | Cylinder, radius 50 nm | 4 | 32 | 0 |
| C04 | Nanofin rotated 45° | 4 | 32 | 0 |
| C05 | Bilayer shifted 175 nm | 4 | 32 | 0 |
| C06 | First-order pillar grating | 4 | 32 | 0 |
| Total | | 44 | 352 | 108 |

## Sampling and interpretation

At fixed incidence, solve the positive wavelength root of
`|u + λ(m/Px, n/Py)|² = ε_port`, where u is the incident transverse wavevector divided by the vacuum wavenumber. The 1D suite selects reflected and transmitted ±1 and transmitted ±2. B06 includes reflected ±2 as well because both exterior indices match. The 2D suite selects the four axial and four diagonal first-shell neighbors on each port. Coincident roots share a single solve. See `channels` for the full list, including both R and T for B06 and C02. The top-level port and order refer only to the first channel.

Sample ±1, ±0.1, ±0.01 and ±0.001 nm around each cutoff. Exact grazing makes unit-flux normalization singular and is excluded. SPECTRA retains zero Rayleigh nudge. Each plan records the original sweep axis and wavelength bounds. A fixed original wavelength gives equal bounds.

Point JSON uses [s, p] polarization pairs and ports 0 (R) and 1 (T). Inspect `threshold_power`, matched power differences, summed orders and amplitude-derived powers. The shared analytical propagation mask enforces zero power on the evanescent side. SPECTRA derives totals from amplitudes. Lumerical supplies independent native totals. B05 and C01 report absorption 1 − R − T and check passivity. The other cases report signed balance R + T − 1.

Reciprocity checks are limited to B01, B02 and B04 with decoupled polarizations at normal incidence. Compare T0 at every wavelength and the negative threshold order m on the propagating side. Launch with transverse wavevector −mG so order m returns to normal. Mirror the stack in z and swap half-spaces for transmission. Reflection uses the original stack. Empty reciprocity results indicate no available pair. Finite truncation may sample different physical wavevector ranges in the two directions.

## Optional SPECTRA comparison

Install the spectra extra and configure LUMAPI_PATH. Add `--run` to prepare and execute both solvers. Alternatively execute all scripts in each selected plan manually and add `--import-mat` to load Lumerical data via lumapi and run SPECTRA. Keep the same case selection, order, grid, slices and output folder for export and import.

Defaults are half-order 16 in 1D and 3 per axis in 2D, with 512 samples per periodic axis. An explicit `--order` applies to every selected case. Use separate output folders for refinement studies. Repeating a run replaces matching files. The diagnostic uses the default SPECTRA Laurent mode, including B02 and B05. Review errors and repeat with higher orders, finer grids and more B04 slices before drawing accuracy conclusions. Execution success alone does not establish convergence.
