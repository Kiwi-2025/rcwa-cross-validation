# Technical appendix

[Return to the four-chapter report](BENCHMARK_REPORT.md) · [Convergence analysis](BENCHMARK_REPORT.md#4-convergence-analysis)

**Far field · 16 cases · 80 excitation points · s and p incidence.** [Numerical data and refinement evidence](results/benchmark.json) · [Conclusion](#conclusion)

## Validation domains

| Domain | Coverage unit | Evidence status |
| --- | --- | --- |
| Far field | 80 excitations / 320 solver-reference pairs | PASS |
| Near field / local absorption / horizontal boundaries | 6/16 cases, one nominal excitation each | PARTIAL_SCOPE |

Far-field comparisons and near-field validation have separate coverage and numerical modes. An unstudied near-field case is not a failure, and a far-field pass does not promote it to a near-field pass.

## Near-field, local absorption and boundary-condition validation

Near-field evidence covers 6/16 cases at one nominal excitation each; 6 selected configurations pass their stated criteria. B01/C01/C05 use native Laurent fields; B05 requires Li factorization and continuous-Dx reconstruction, while its native Laurent control remains unverified. Far-field agreement alone does not establish local field accuracy. These results do not certify all solvers, all sweep points or all material-boundary traces.

| Case | Near-field status | Wavelength / theta / phi | grcwa mode | Half-order | Volume vs 1-R-T error | Horizontal Et/Ht relative jump | grcwa/torcwa internal E/H |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | NOT_STUDIED | — | — | — | — | — | — |
| A02 | PASS (nominal only) | 550 nm / 0° / 0° | native Laurent | 0 | 1.11e-16 | 4.08e-16 | PASS |
| A03 | NOT_STUDIED | — | — | — | — | — | — |
| A04 | PASS (nominal only) | 1550 nm / 0° / 0° | native Laurent | 0 | 5.9e-17 | 8.09e-16 | PASS |
| B01 | PASS (nominal only) | 820 nm / 0° / 0° | native Laurent | 128 | 1.21e-12 | 4.56e-15 | PASS |
| B02 | NOT_STUDIED | — | — | — | — | — | — |
| B03 | NOT_STUDIED | — | — | — | — | — | — |
| B04 | NOT_STUDIED | — | — | — | — | — | — |
| B05 | PASS (nominal only) | 1550 nm / 0° / 0° | 1D Li + continuous-Dx reconstruction | 512 | 2.96e-09 | 1.83e-12 | NOT_TESTED |
| B06 | NOT_STUDIED | — | — | — | — | — | — |
| C01 | PASS (nominal only) | 700 nm / 0° / 0° | native Laurent | 15 | 2.06e-14 | 2.08e-15 | PASS |
| C02 | NOT_STUDIED | — | — | — | — | — | — |
| C03 | NOT_STUDIED | — | — | — | — | — | — |
| C04 | NOT_STUDIED | — | — | — | — | — | — |
| C05 | PASS (nominal only) | 1550 nm / 0° / 0° | native Laurent | 13 | 2.11e-15 | 3.54e-14 | PASS |
| C06 | NOT_STUDIED | — | — | — | — | — | — |

Absorption is integrated independently from Im(eps)|E|^2 and compared with 1-R-T and per-layer flux loss. The horizontal tangential residual tests native interface algebra. The reconstructed B05 mode has no matched cross-framework internal-field comparison. [Method and reproduction](docs/nearfield.md) · [Full near-field refinement evidence](results/nearfield/followup/README.md)

![Near-field convergence by numerical mode](results/nearfield/followup/convergence.png)

## Far-field convergence and agreement

An agreement row uses only common points with matching propagating orders and convergence evidence from both solvers. Power-only pairs contribute power metrics. Full pairs also contribute complex amplitude and phase. A dash indicates missing paired evidence.

Class C requires the recorded solver cohort to certify the same observables at a point. Its comparisons against Lumerical are admitted together. Untested additions are listed separately.

## Case overview

| Case | Optical structure | Points | Power pairs | Full pairs | Status |
| --- | --- | --- | --- | --- | --- |
| [A01](#a01) | Fresnel interface | 14 | 56/56 | 56/56 | Pass |
| [A02](#a02) | Antireflection film | 5 | 20/20 | 20/20 | Pass |
| [A03](#a03) | DBR mirror | 5 | 20/20 | 20/20 | Pass |
| [A04](#a04) | Absorbing metal film | 3 | 12/12 | 12/12 | Pass |
| [B01](#b01) | Binary dielectric grating | 4 | 16/16 | 16/16 | Pass |
| [B02](#b02) | High-contrast grating | 5 | 20/20 | 20/20 | Pass with Li adapters |
| [B03](#b03) | Conical incidence | 5 | 20/20 | 20/20 | Pass |
| [B04](#b04) | Trapezoidal grating | 4 | 16/16 | 16/16 | Pass |
| [B05](#b05) | Wire-grid polarizer | 3 | 12/12 | 12/12 | Pass with Li adapters |
| [B06](#b06) | Volume index grating | 7 | 28/28 | 28/28 | Pass |
| [C01](#c01) | Perforated absorbing film | 3 | 12/12 | 12/12 | Pass |
| [C02](#c02) | Perforated dielectric slab | 3 | 12/12 | 12/12 | Pass |
| [C03](#c03) | Dielectric cylindrical meta-atom | 3 | 12/12 | 12/12 | Pass |
| [C04](#c04) | Shallow rotated nanofin | 5 | 20/20 | 20/20 | Pass |
| [C05](#c05) | Shifted dielectric bilayer | 9 | 36/36 | 36/36 | Pass |
| [C06](#c06) | First-order dielectric grating | 2 | 8/8 | 8/8 | Pass |

![Per-solver convergence coverage](results/figures/convergence-coverage.png)

The agreement plot uses the largest difference among the eligible pairs for each solver and case. The dashed line marks the comparison tolerance. The case tables identify where a Li adapter is used.

![Comparison differences divided by their acceptance tolerances](results/figures/convergence-agreement.png)

## Verification method

The study uses 80 published excitation points. For A, homogeneous planar layers require only the zero transverse harmonic. The independent Fresnel or multilayer solution checks the computed result at each point. The absolute power and amplitude tolerance is 1e-8.

For periodic structures, each active axis changes while the other settings are held fixed. The absolute refinement thresholds are 2.5e-4 in power and complex amplitude and 0.25° in eligible phase. The cross-solver thresholds are 1e-3 and 0.5°. Phase applies when both channel powers are at least 1e-4. The settings tables give within-solver changes for any remaining refinement limits. B uses solver-specific order, mesh, and slice refinements, including a 0.05° phase refinement at 920 nm for B03 Meent. [Ansys RCWA solver and Fourier settings](https://optics.ansys.com/hc/en-us/articles/12959229278611-RCWA-Solver-Simulation-Object)

For B02 and B05, Lumerical uses its 2D Li mode with permuted transverse coordinates. The direct 2D and 3D controls agreed within 7.7e-12 in complex amplitude at the tested settings. B04 uses the staircase geometry in a single 2D polygon. The B field phase uses the common transverse origin after removing the native half-sample shift on propagating nonzero orders.

The B02 and B05 follow-up uses two successive Fourier and raster refinements. [Li's Fourier factorization rules](https://opg.optica.org/josaa/abstract.cfm?uri=josaa-13-9-1870)

The B04 follow-up fixes the 128-slice staircase for the Fourier comparisons and uses the final reported Fourier basis for separate grid and slice tests. At 620 nm the slice study brackets the 128-slice production setting with 96 and 192 slices. Meent uses half-order 128 at that point with 108 and 148 as adjacent checks.

The representative two-dimensional cases use shallow, moderate-contrast structures. Each solver checks two successive Fourier refinements at fixed geometry resolution and doubles the transverse grid at fixed Fourier order. The production setting is the middle order in the first passing three-order window. C06 refines the x and y orders separately. Each checked setting must pass the energy, passivity, order-sum, and power normalization checks to 1e-6.

## Software

| Software or runtime | Version or device |
| --- | --- |
| Python | 3.11.8 |
| rcwa-cross-validation | 0.2.0 |
| numpy | 2.4.6 |
| scipy | 1.17.1 |
| matplotlib | 3.10.8 |
| PyYAML | 6.0.3 |
| threadpoolctl | 3.8.0 |
| meent | 0.13.2 |
| grcwa | 0.1.2 |
| torcwa | 0.1.4.2 |
| torch | 2.8.0+cu128 |
| jupyterlab | 4.6.6 |
| ipykernel | 7.4.0 |
| torcwa CUDA runtime | 12.8 |
| torcwa GPU | NVIDIA GeForce RTX 4060 Laptop GPU |
| lumerical | v252 |
| Lumerical build | 8.34.4175 |
| SPECTRA-RCWA | 1.6.2 |
| SPECTRA Python | 3.11.18 |
| SPECTRA torch | 2.8.0+cu126 |
| SPECTRA CUDA runtime | 12.6 |
| SPECTRA GPU | NVIDIA GeForce RTX 3090 |
| SPECTRA OS | Linux-5.15.0-128-generic-x86_64-with-glibc2.35 |

## SPECTRA-RCWA GPU validation

SPECTRA-RCWA 1.6.2 was evaluated in complex128 on NVIDIA GeForce RTX 3090, using Python 3.11.18, PyTorch 2.8.0+cu126 and CUDA 12.6. All 80 excitation points have recorded GPU calculations. 80/80 eligible power pairs and 80/80 eligible full pairs agree with the existing independently converged Lumerical samples.

| Max power difference | Max complex-amplitude difference | Max phase difference (deg) |
| --- | --- | --- |
| 1.27e-05 | 0.000154 | 0.235 |

The primary B02 and B05 SPECTRA rows use its upstream Li factorization; the original Laurent results and their refinement limits remain in the dataset and default-mode tables. B04 receives additional Fourier and slice checks. SPECTRA's B refinement grids satisfy grid >= 4 * maximum half-order + 1 for every independent order/grid combination. Acceptance tolerances are unchanged. The historical meent, torcwa, grcwa and Lumerical samples are preserved; Lumerical was not rerun on the GPU server.

Recorded wall times belong to individual sampled settings, not complete convergence searches. Peak allocated GPU memory is retained where measured. The original cohort and SPECTRA used different hardware and CUDA builds, so these measurements do not establish a speed ranking.

| Case | Final samples | Sum final-sample wall time (s) | Max final-sample wall time (s) | Max measured GPU allocation (MiB) | Samples with memory measurement |
| --- | --- | --- | --- | --- | --- |
| A01 | 14 | 0.505 | 0.357 | 8.2 | 14/14 |
| A02 | 5 | 0.057 | 0.012 | 8.2 | 5/5 |
| A03 | 5 | 0.314 | 0.070 | 8.3 | 5/5 |
| A04 | 3 | 0.035 | 0.012 | 8.2 | 3/3 |
| B01 | 4 | 4.674 | 1.560 | — | 0/4 |
| B02 | 5 | 0.806 | 0.477 | 34.5 | 5/5 |
| B03 | 5 | 2.287 | 0.789 | — | 0/5 |
| B04 | 4 | 34.840 | 9.924 | 4218.9 | 3/4 |
| B05 | 3 | 0.452 | 0.151 | 55.3 | 3/3 |
| B06 | 7 | 0.183 | 0.054 | — | 0/7 |
| C01 | 3 | 0.569 | 0.418 | 70.4 | 3/3 |
| C02 | 3 | 0.226 | 0.076 | 70.4 | 3/3 |
| C03 | 3 | 2.417 | 0.807 | 358.7 | 3/3 |
| C04 | 5 | 0.723 | 0.238 | 175.4 | 5/5 |
| C05 | 9 | 1.423 | 0.215 | 104.4 | 9/9 |
| C06 | 2 | 0.476 | 0.238 | 175.4 | 2/2 |

## A · Planar structures

### A01

**Fresnel interface**

[Notebook and physical model](cases/A/A01/A01.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-a01)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 14/14 | 14 | 14/14 | 14 | 9.59e-14 | 1.59e-13 | 1.24e-11 |
| torcwa | 14/14 | 14 | 14/14 | 14 | 9.6e-14 | 1.59e-13 | 1.24e-11 |
| grcwa | 14/14 | 14 | 14/14 | 14 | 9.63e-14 | 1.59e-13 | 1.24e-11 |
| spectra | 14/14 | 14 | 14/14 | 14 | 9.67e-14 | 1.59e-13 | 1.24e-11 |

Near-field evidence: NOT_STUDIED.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 0 | 2 | 1 | 14 | 14 | — | — | — |
| torcwa | native | 0 | 2 | 1 | 14 | 14 | — | — | — |
| grcwa | native | 0 | 2 | 1 | 14 | 14 | — | — | — |
| lumerical | native | 0 | 2 | 1 | 14 | 14 | — | — | — |
| spectra | native | 0 | 2 | 1 | 14 | 14 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 |
| torcwa | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 |
| grcwa | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 |
| spectra | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 | 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / theta_deg=0.0 |
| 1 | variant=nominal / theta_deg=30.0 |
| 2 | variant=nominal / theta_deg=40.0 |
| 3 | variant=nominal / theta_deg=45.0 |
| 4 | variant=nominal / theta_deg=56.309932474 |
| 5 | variant=nominal / theta_deg=65.0 |
| 6 | variant=nominal / theta_deg=80.0 |
| 7 | variant=reverse / epsilon_incident=2.25 / epsilon_exit=1.0 / theta_deg=0.0 |
| 8 | variant=reverse / epsilon_incident=2.25 / epsilon_exit=1.0 / theta_deg=30.0 |
| 9 | variant=reverse / epsilon_incident=2.25 / epsilon_exit=1.0 / theta_deg=40.0 |
| 10 | variant=reverse / epsilon_incident=2.25 / epsilon_exit=1.0 / theta_deg=45.0 |
| 11 | variant=reverse / epsilon_incident=2.25 / epsilon_exit=1.0 / theta_deg=56.309932474 |
| 12 | variant=reverse / epsilon_incident=2.25 / epsilon_exit=1.0 / theta_deg=65.0 |
| 13 | variant=reverse / epsilon_incident=2.25 / epsilon_exit=1.0 / theta_deg=80.0 |

![A01 geometry](results/figures/A01/geometry.png)

</details>

### A02

**Antireflection film**

[Notebook and physical model](cases/A/A02/A02.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-a02)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 5/5 | 5 | 5/5 | 5 | 1.47e-14 | 7.9e-15 | 2.16e-12 |
| torcwa | 5/5 | 5 | 5/5 | 5 | 1.48e-14 | 8.05e-15 | 1.72e-12 |
| grcwa | 5/5 | 5 | 5/5 | 5 | 1.52e-14 | 8.49e-15 | 1.65e-12 |
| spectra | 5/5 | 5 | 5/5 | 5 | 1.43e-14 | 8.21e-15 | 1.64e-12 |

Near-field evidence: PASS at the nominal excitation only; see the integrated near-field table.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 0 | 2 | 1 | 5 | 5 | — | — | — |
| torcwa | native | 0 | 2 | 1 | 5 | 5 | — | — | — |
| grcwa | native | 0 | 2 | 1 | 5 | 5 | — | — | — |
| lumerical | native | 0 | 2 | 1 | 5 | 5 | — | — | — |
| spectra | native | 0 | 2 | 1 | 5 | 5 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| torcwa | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| grcwa | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| spectra | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / wavelength_nm=400.0 |
| 1 | variant=nominal / wavelength_nm=500.0 |
| 2 | variant=nominal / wavelength_nm=550.0 |
| 3 | variant=nominal / wavelength_nm=650.0 |
| 4 | variant=nominal / wavelength_nm=800.0 |

![A02 geometry](results/figures/A02/geometry.png)

</details>

### A03

**DBR mirror**

[Notebook and physical model](cases/A/A03/A03.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-a03)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 5/5 | 5 | 5/5 | 5 | 2.55e-13 | 1.38e-13 | 1.95e-11 |
| torcwa | 5/5 | 5 | 5/5 | 5 | 2.51e-13 | 1.36e-13 | 1.92e-11 |
| grcwa | 5/5 | 5 | 5/5 | 5 | 2.53e-13 | 1.36e-13 | 1.92e-11 |
| spectra | 5/5 | 5 | 5/5 | 5 | 2.63e-13 | 1.36e-13 | 1.87e-11 |

Near-field evidence: NOT_STUDIED.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 0 | 2 | 1 | 5 | 5 | — | — | — |
| torcwa | native | 0 | 2 | 1 | 5 | 5 | — | — | — |
| grcwa | native | 0 | 2 | 1 | 5 | 5 | — | — | — |
| lumerical | native | 0 | 2 | 1 | 5 | 5 | — | — | — |
| spectra | native | 0 | 2 | 1 | 5 | 5 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| torcwa | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| grcwa | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| spectra | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / wavelength_nm=1100.0 |
| 1 | variant=nominal / wavelength_nm=1300.0 |
| 2 | variant=nominal / wavelength_nm=1550.0 |
| 3 | variant=nominal / wavelength_nm=1800.0 |
| 4 | variant=nominal / wavelength_nm=2000.0 |

![A03 geometry](results/figures/A03/geometry.png)

</details>

### A04

**Absorbing metal film**

[Notebook and physical model](cases/A/A04/A04.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-a04)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 3/3 | 3 | 3/3 | 3 | 1.44e-15 | 5.25e-15 | 3.04e-13 |
| torcwa | 3/3 | 3 | 3/3 | 3 | 1.33e-15 | 5.16e-15 | 2.98e-13 |
| grcwa | 3/3 | 3 | 3/3 | 3 | 1.55e-15 | 5.19e-15 | 2.99e-13 |
| spectra | 3/3 | 3 | 3/3 | 3 | 1.55e-15 | 5.25e-15 | 3.04e-13 |

Near-field evidence: PASS at the nominal excitation only; see the integrated near-field table.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 0 | 2 | 1 | 3 | 3 | — | — | — |
| torcwa | native | 0 | 2 | 1 | 3 | 3 | — | — | — |
| grcwa | native | 0 | 2 | 1 | 3 | 3 | — | — | — |
| lumerical | native | 0 | 2 | 1 | 3 | 3 | — | — | — |
| spectra | native | 0 | 2 | 1 | 3 | 3 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2 | 0, 1, 2 |
| torcwa | 0, 1, 2 | 0, 1, 2 |
| grcwa | 0, 1, 2 | 0, 1, 2 |
| spectra | 0, 1, 2 | 0, 1, 2 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / wavelength_nm=1200.0 |
| 1 | variant=nominal / wavelength_nm=1500.0 |
| 2 | variant=nominal / wavelength_nm=1800.0 |

![A04 geometry](results/figures/A04/geometry.png)

</details>

## B · One-dimensional periodic structures

### B01

**Binary dielectric grating**

[Notebook and physical model](cases/B/B01/B01.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-b01) · [Cutoff charts](BENCHMARK_REPORT.md#cutoff-b01)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 4/4 | 4 | 4/4 | 4 | 0.000226 | 0.000816 | 0.159 |
| torcwa | 4/4 | 4 | 4/4 | 4 | 1.15e-05 | 3.59e-05 | 0.00638 |
| grcwa | 4/4 | 4 | 4/4 | 4 | 1.15e-05 | 3.59e-05 | 0.00638 |
| spectra | 4/4 | 4 | 4/4 | 4 | 5.87e-06 | 2.12e-05 | 0.00222 |

Near-field evidence: PASS at the nominal excitation only; see the integrated near-field table.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 24 | 2048 | 1 | 4 | 4 | — | — | — |
| torcwa | native | 224 / 288 | 2048 | 1 | 4 | 4 | — | — | — |
| grcwa | native | 224 / 288 | 2048 | 1 | 4 | 4 | — | — | — |
| lumerical | 3D single ky sector | 224 / 288 | 2048 / 4096 | 1 | 4 | 4 | — | — | — |
| spectra | native | 224 / 288 | 4096 | 1 | 4 | 4 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2, 3 | 0, 1, 2, 3 |
| torcwa | 0, 1, 2, 3 | 0, 1, 2, 3 |
| grcwa | 0, 1, 2, 3 | 0, 1, 2, 3 |
| spectra | 0, 1, 2, 3 | 0, 1, 2, 3 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / wavelength_nm=620.0 |
| 1 | variant=nominal / wavelength_nm=820.0 |
| 2 | variant=nominal / wavelength_nm=1050.0 |
| 3 | variant=nominal / wavelength_nm=1580.0 |

![B01 geometry](results/figures/B01/geometry.png)

</details>

### B02

**High-contrast grating**

[Notebook and physical model](cases/B/B02/B02.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-b02) · [Cutoff charts](BENCHMARK_REPORT.md#cutoff-b02)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 5/5 | 5 | 5/5 | 5 | 1.3e-06 | 2.28e-06 | 0.000159 |
| torcwa (Li adapter) | 5/5 | 5 | 5/5 | 5 | 5.96e-13 | 3.67e-12 | 3.51e-10 |
| grcwa (Li adapter) | 5/5 | 5 | 5/5 | 5 | 1.14e-11 | 1.26e-11 | 3.71e-10 |
| spectra (Li adapter) | 5/5 | 5 | 5/5 | 5 | 4.06e-12 | 4.62e-12 | 1.13e-10 |

Near-field evidence: NOT_STUDIED.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 72 | 2048 | 1 | 5 | 5 | — | — | — |
| torcwa | 1D Li inverse rule | 72 | 2048 | 1 | 5 | 5 | — | — | — |
| grcwa | 1D Li inverse rule | 72 | 2048 | 1 | 5 | 5 | — | — | — |
| lumerical | 2D Li factorization | 72 | 2048 | 1 | 5 | 5 | — | — | — |
| spectra | 1D Li inverse rule | 72 | 2048 | 1 | 5 | 5 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| torcwa (Li adapter) | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| grcwa (Li adapter) | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| spectra (Li adapter) | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / wavelength_nm=1200.0 |
| 1 | variant=nominal / wavelength_nm=1400.0 |
| 2 | variant=nominal / wavelength_nm=1550.0 |
| 3 | variant=nominal / wavelength_nm=1650.0 |
| 4 | variant=nominal / wavelength_nm=1800.0 |

![B02 geometry](results/figures/B02/geometry.png)

</details>

**Default open-source modes.** The primary rows use the Li adapter where indicated. The adapter replaces the material multiplication normal to the grating interface with the inverse Fourier rule and uses each library's eigensolver and scattering calculation. The default modes retain the following independently eligible comparisons.

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| torcwa | 4/5 | 4 | 0/5 | 0 | 0.000574 | — | — |
| grcwa | 4/5 | 4 | 0/5 | 0 | 0.000574 | — | — |
| spectra | 4/5 | 4 | 0/5 | 0 | 0.000574 | — | — |

Within-solver changes at higher default Fourier orders

| Solver | Point | Coarse half-order | Fine half-order | Grid | Max power change | Max amplitude change |
| --- | --- | --- | --- | --- | --- | --- |
| grcwa | 0 | 288 | 384 | 4096 | 0.000953 | 0.00115 |
| grcwa | 0 | 384 | 512 | 4096 | 0.000728 | 0.000878 |

### B03

**Conical incidence**

[Notebook and physical model](cases/B/B03/B03.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-b03) · [Cutoff charts](BENCHMARK_REPORT.md#cutoff-b03)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 5/5 | 5 | 5/5 | 5 | 0.000316 | 0.000615 | 0.45 |
| torcwa | 5/5 | 5 | 5/5 | 5 | 1.03e-11 | 1.65e-11 | 8.02e-09 |
| grcwa | 5/5 | 5 | 5/5 | 5 | 2.67e-11 | 2.07e-11 | 3.86e-09 |
| spectra | 5/5 | 5 | 5/5 | 5 | 6.25e-06 | 1.66e-05 | 0.0067 |

Near-field evidence: NOT_STUDIED.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 16 / 24 / 54 | 2048 | 1 | 5 | 5 | — | — | — |
| torcwa | native | 168 / 224 | 2048 | 1 | 5 | 5 | — | — | — |
| grcwa | native | 168 / 224 | 2048 | 1 | 5 | 5 | — | — | — |
| lumerical | 3D single ky sector | 168 / 224 | 2048 | 1 | 5 | 5 | — | — | — |
| spectra | native | 168 / 224 | 4096 | 1 | 5 | 5 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| torcwa | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| grcwa | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| spectra | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / wavelength_nm=710.0 |
| 1 | variant=nominal / wavelength_nm=920.0 |
| 2 | variant=nominal / wavelength_nm=1180.0 |
| 3 | variant=nominal / wavelength_nm=1520.0 |
| 4 | variant=nominal / wavelength_nm=1800.0 |

![B03 geometry](results/figures/B03/geometry.png)

</details>

### B04

**Trapezoidal grating**

[Notebook and physical model](cases/B/B04/B04.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-b04) · [Cutoff charts](BENCHMARK_REPORT.md#cutoff-b04)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 4/4 | 4 | 4/4 | 4 | 0.000325 | 0.00094 | 0.375 |
| torcwa | 4/4 | 4 | 4/4 | 4 | 1.27e-05 | 0.000154 | 0.0244 |
| grcwa | 4/4 | 4 | 4/4 | 4 | 1.27e-05 | 0.000154 | 0.0244 |
| spectra | 4/4 | 4 | 4/4 | 4 | 1.27e-05 | 0.000154 | 0.0244 |

Near-field evidence: NOT_STUDIED.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 54 / 81 / 108 / 128 | 5120 | 32 / 128 | 4 | 4 | — | — | — |
| torcwa | native | 108 / 148 | 5120 | 128 | 4 | 4 | — | — | — |
| grcwa | native | 108 / 148 | 5120 | 128 | 4 | 4 | — | — | — |
| lumerical | 2D staircase polygon | 108 / 148 | 5120 | 32 / 128 | 4 | 4 | — | — | — |
| spectra | native | 108 / 148 | 5120 | 128 | 4 | 4 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2, 3 | 0, 1, 2, 3 |
| torcwa | 0, 1, 2, 3 | 0, 1, 2, 3 |
| grcwa | 0, 1, 2, 3 | 0, 1, 2, 3 |
| spectra | 0, 1, 2, 3 | 0, 1, 2, 3 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / wavelength_nm=620.0 |
| 1 | variant=nominal / wavelength_nm=820.0 |
| 2 | variant=nominal / wavelength_nm=1050.0 |
| 3 | variant=nominal / wavelength_nm=1550.0 |

![B04 geometry](results/figures/B04/geometry.png)

</details>

**Slice refinement at 620 nm.** Each change uses a fixed Fourier half-order of 148 and a fixed transverse grid. The production setting is 128 slices and is checked in both directions.

| Solver | Amplitude change from 64 to 128 slices | Largest change across 96, 128, and 192 slices |
| --- | --- | --- |
| torcwa | 0.000272 | 8.65e-05 |
| grcwa | 0.000272 | 8.65e-05 |
| lumerical | 0.000272 | 8.8e-05 |
| spectra | 0.000272 | 8.65e-05 |

### B05

**Wire-grid polarizer**

[Notebook and physical model](cases/B/B05/B05.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-b05) · [Cutoff charts](BENCHMARK_REPORT.md#cutoff-b05)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 3/3 | 3 | 3/3 | 3 | 4.35e-06 | 2.47e-06 | 0.000384 |
| torcwa (Li adapter) | 3/3 | 3 | 3/3 | 3 | 1.57e-11 | 1.26e-11 | 7.4e-10 |
| grcwa (Li adapter) | 3/3 | 3 | 3/3 | 3 | 3.03e-11 | 3.22e-11 | 1.86e-09 |
| spectra (Li adapter) | 3/3 | 3 | 3/3 | 3 | 1.3e-11 | 6.98e-12 | 7.57e-10 |

Near-field evidence: PASS at the nominal excitation only; see the integrated near-field table.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 96 | 2048 | 1 | 3 | 3 | — | — | — |
| torcwa | 1D Li inverse rule | 96 | 2048 | 1 | 3 | 3 | — | — | — |
| grcwa | 1D Li inverse rule | 96 | 2048 | 1 | 3 | 3 | — | — | — |
| lumerical | 2D Li factorization | 96 | 2048 | 1 | 3 | 3 | — | — | — |
| spectra | 1D Li inverse rule | 96 | 2048 | 1 | 3 | 3 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2 | 0, 1, 2 |
| torcwa (Li adapter) | 0, 1, 2 | 0, 1, 2 |
| grcwa (Li adapter) | 0, 1, 2 | 0, 1, 2 |
| spectra (Li adapter) | 0, 1, 2 | 0, 1, 2 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / wavelength_nm=1200.0 |
| 1 | variant=nominal / wavelength_nm=1500.0 |
| 2 | variant=nominal / wavelength_nm=1800.0 |

![B05 geometry](results/figures/B05/geometry.png)

</details>

**Default open-source modes.** The primary rows use the Li adapter where indicated. The adapter replaces the material multiplication normal to the grating interface with the inverse Fourier rule and uses each library's eigensolver and scattering calculation. The default modes retain the following independently eligible comparisons.

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| torcwa | 0/3 | 0 | 0/3 | 0 | — | — | — |
| grcwa | 0/3 | 0 | 0/3 | 0 | — | — | — |
| spectra | 0/3 | 0 | 0/3 | 0 | — | — | — |

Within-solver changes at higher default Fourier orders

| Solver | Point | Coarse half-order | Fine half-order | Grid | Max power change | Max amplitude change |
| --- | --- | --- | --- | --- | --- | --- |
| torcwa | 0 | 288 | 384 | 16384 | 0.0097 | 0.00532 |
| torcwa | 0 | 384 | 512 | 16384 | 0.00862 | 0.00585 |

### B06

**Volume index grating**

[Notebook and physical model](cases/B/B06/B06.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-b06) · [Cutoff charts](BENCHMARK_REPORT.md#cutoff-b06)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 7/7 | 7 | 7/7 | 7 | 5.95e-05 | 7.79e-05 | 0.00534 |
| torcwa | 7/7 | 7 | 7/7 | 7 | 8.35e-14 | 2.08e-13 | 2.12e-11 |
| grcwa | 7/7 | 7 | 7/7 | 7 | 8.71e-14 | 1.08e-11 | 2.49e-11 |
| spectra | 7/7 | 7 | 7/7 | 7 | 1.27e-13 | 1.91e-13 | 1.82e-11 |

Near-field evidence: NOT_STUDIED.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 8 | 128 / 256 | 1 | 7 | 7 | — | — | — |
| torcwa | native | 8 | 128 | 1 | 7 | 7 | — | — | — |
| grcwa | native | 8 | 128 | 1 | 7 | 7 | — | — | — |
| lumerical | 3D single ky sector | 8 | 128 | 1 | 7 | 7 | — | — | — |
| spectra | native | 8 | 256 | 1 | 7 | 7 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2, 3, 4, 5, 6 | 0, 1, 2, 3, 4, 5, 6 |
| torcwa | 0, 1, 2, 3, 4, 5, 6 | 0, 1, 2, 3, 4, 5, 6 |
| grcwa | 0, 1, 2, 3, 4, 5, 6 | 0, 1, 2, 3, 4, 5, 6 |
| spectra | 0, 1, 2, 3, 4, 5, 6 | 0, 1, 2, 3, 4, 5, 6 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / theta_deg=8.0 |
| 1 | variant=nominal / theta_deg=10.0 |
| 2 | variant=nominal / theta_deg=11.5 |
| 3 | variant=nominal / theta_deg=12.0 |
| 4 | variant=nominal / theta_deg=12.5 |
| 5 | variant=nominal / theta_deg=14.0 |
| 6 | variant=nominal / theta_deg=16.0 |

![B06 geometry](results/figures/B06/geometry.png)

</details>

## C · Two-dimensional periodic structures

![Representative class C optical responses](results/figures/class-c-responses.png)

### C01

**Perforated absorbing film**

[Notebook and physical model](cases/C/C01/C01.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-c01) · [Cutoff charts](BENCHMARK_REPORT.md#cutoff-c01)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 3/3 | 3 | 3/3 | 3 | 0.00017 | 0.000493 | 0.137 |
| torcwa | 3/3 | 3 | 3/3 | 3 | 2.49e-06 | 1.35e-05 | 0.00378 |
| grcwa | 3/3 | 3 | 3/3 | 3 | 2.49e-06 | 1.35e-05 | 0.00378 |
| spectra | 3/3 | 3 | 3/3 | 3 | 2.49e-06 | 1.35e-05 | 0.00378 |

Near-field evidence: PASS at the nominal excitation only; see the integrated near-field table.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 7 | 480 | 1 | 3 | 3 | — | — | — |
| torcwa | native | 7 | 480 | 1 | 3 | 3 | — | — | — |
| grcwa | native | 7 | 480 | 1 | 3 | 3 | — | — | — |
| lumerical | 3D rectangular CAD | 7 | 480 | 1 | 3 | 3 | — | — | — |
| spectra | native | 7 | 480 | 1 | 3 | 3 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2 | 0, 1, 2 |
| torcwa | 0, 1, 2 | 0, 1, 2 |
| grcwa | 0, 1, 2 | 0, 1, 2 |
| spectra | 0, 1, 2 | 0, 1, 2 |

Certified settings at compared points (half-order / grid)

| Point | Common evidence | meent | torcwa | grcwa | spectra | Lumerical |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Full | 7 / 480 | 7 / 480 | 7 / 480 | 7 / 480 | 7 / 480 |
| 1 | Full | 7 / 480 | 7 / 480 | 7 / 480 | 7 / 480 | 7 / 480 |
| 2 | Full | 7 / 480 | 7 / 480 | 7 / 480 | 7 / 480 | 7 / 480 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / wavelength_nm=650.0 |
| 1 | variant=nominal / wavelength_nm=700.0 |
| 2 | variant=nominal / wavelength_nm=780.0 |

![C01 geometry](results/figures/C01/geometry.png)

</details>

### C02

**Perforated dielectric slab**

[Notebook and physical model](cases/C/C02/C02.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-c02) · [Cutoff charts](BENCHMARK_REPORT.md#cutoff-c02)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 3/3 | 3 | 3/3 | 3 | 0.000275 | 0.00076 | 0.0437 |
| torcwa | 3/3 | 3 | 3/3 | 3 | 6e-06 | 1.65e-05 | 0.00095 |
| grcwa | 3/3 | 3 | 3/3 | 3 | 6e-06 | 1.65e-05 | 0.00095 |
| spectra | 3/3 | 3 | 3/3 | 3 | 6e-06 | 1.65e-05 | 0.00095 |

Near-field evidence: NOT_STUDIED.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 7 | 480 | 1 | 3 | 3 | — | — | — |
| torcwa | native | 7 | 480 | 1 | 3 | 3 | — | — | — |
| grcwa | native | 7 | 480 | 1 | 3 | 3 | — | — | — |
| lumerical | 3D rectangular CAD | 7 | 480 | 1 | 3 | 3 | — | — | — |
| spectra | native | 7 | 480 | 1 | 3 | 3 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2 | 0, 1, 2 |
| torcwa | 0, 1, 2 | 0, 1, 2 |
| grcwa | 0, 1, 2 | 0, 1, 2 |
| spectra | 0, 1, 2 | 0, 1, 2 |

Certified settings at compared points (half-order / grid)

| Point | Common evidence | meent | torcwa | grcwa | spectra | Lumerical |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Full | 7 / 480 | 7 / 480 | 7 / 480 | 7 / 480 | 7 / 480 |
| 1 | Full | 7 / 480 | 7 / 480 | 7 / 480 | 7 / 480 | 7 / 480 |
| 2 | Full | 7 / 480 | 7 / 480 | 7 / 480 | 7 / 480 | 7 / 480 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / normalized_frequency=0.42 |
| 1 | variant=nominal / normalized_frequency=0.48 |
| 2 | variant=nominal / normalized_frequency=0.54 |

![C02 geometry](results/figures/C02/geometry.png)

</details>

### C03

**Dielectric cylindrical meta-atom**

[Notebook and physical model](cases/C/C03/C03.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-c03) · [Cutoff charts](BENCHMARK_REPORT.md#cutoff-c03)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 3/3 | 3 | 3/3 | 3 | 0.000175 | 0.000837 | 0.0982 |
| torcwa | 3/3 | 3 | 3/3 | 3 | 6.31e-06 | 2.97e-05 | 0.00335 |
| grcwa | 3/3 | 3 | 3/3 | 3 | 6.31e-06 | 2.97e-05 | 0.00335 |
| spectra | 3/3 | 3 | 3/3 | 3 | 6.31e-06 | 2.97e-05 | 0.00335 |

Near-field evidence: NOT_STUDIED.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 11 | 480 | 1 | 3 | 3 | — | — | — |
| torcwa | native | 11 | 480 | 1 | 3 | 3 | — | — | — |
| grcwa | native | 11 | 480 | 1 | 3 | 3 | — | — | — |
| lumerical | 3D rectangular CAD | 11 | 480 | 1 | 3 | 3 | — | — | — |
| spectra | native | 11 | 480 | 1 | 3 | 3 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2 | 0, 1, 2 |
| torcwa | 0, 1, 2 | 0, 1, 2 |
| grcwa | 0, 1, 2 | 0, 1, 2 |
| spectra | 0, 1, 2 | 0, 1, 2 |

Certified settings at compared points (half-order / grid)

| Point | Common evidence | meent | torcwa | grcwa | spectra | Lumerical |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Full | 11 / 480 | 11 / 480 | 11 / 480 | 11 / 480 | 11 / 480 |
| 1 | Full | 11 / 480 | 11 / 480 | 11 / 480 | 11 / 480 | 11 / 480 |
| 2 | Full | 11 / 480 | 11 / 480 | 11 / 480 | 11 / 480 | 11 / 480 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / radius_nm=50.0 |
| 1 | variant=nominal / radius_nm=55.0 |
| 2 | variant=nominal / radius_nm=60.0 |

![C03 geometry](results/figures/C03/geometry.png)

</details>

### C04

**Shallow rotated nanofin**

[Notebook and physical model](cases/C/C04/C04.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-c04) · [Cutoff charts](BENCHMARK_REPORT.md#cutoff-c04)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 5/5 | 5 | 5/5 | 5 | 0.000217 | 0.000958 | 0.136 |
| torcwa | 5/5 | 5 | 5/5 | 5 | 1.22e-05 | 5.45e-05 | 0.00786 |
| grcwa | 5/5 | 5 | 5/5 | 5 | 1.22e-05 | 5.45e-05 | 0.00786 |
| spectra | 5/5 | 5 | 5/5 | 5 | 1.22e-05 | 5.45e-05 | 0.00786 |

Near-field evidence: NOT_STUDIED.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 7 | 768 | 1 | 5 | 5 | — | — | — |
| torcwa | native | 7 / 9 | 768 | 1 | 5 | 5 | — | — | — |
| grcwa | native | 7 / 9 | 768 | 1 | 5 | 5 | — | — | — |
| lumerical | 3D rectangular CAD | 7 / 9 | 768 | 1 | 5 | 5 | — | — | — |
| spectra | native | 7 / 9 | 768 | 1 | 5 | 5 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| torcwa | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| grcwa | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |
| spectra | 0, 1, 2, 3, 4 | 0, 1, 2, 3, 4 |

Certified settings at compared points (half-order / grid)

| Point | Common evidence | meent | torcwa | grcwa | spectra | Lumerical |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Full | 7 / 768 | 9 / 768 | 9 / 768 | 9 / 768 | 9 / 768 |
| 1 | Full | 7 / 768 | 7 / 768 | 7 / 768 | 7 / 768 | 7 / 768 |
| 2 | Full | 7 / 768 | 7 / 768 | 7 / 768 | 7 / 768 | 7 / 768 |
| 3 | Full | 7 / 768 | 7 / 768 | 7 / 768 | 7 / 768 | 7 / 768 |
| 4 | Full | 7 / 768 | 9 / 768 | 9 / 768 | 9 / 768 | 9 / 768 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / rotation_deg=0.0 |
| 1 | variant=nominal / rotation_deg=22.5 |
| 2 | variant=nominal / rotation_deg=45.0 |
| 3 | variant=nominal / rotation_deg=67.5 |
| 4 | variant=nominal / rotation_deg=90.0 |

![C04 geometry](results/figures/C04/geometry.png)

</details>

### C05

**Shifted dielectric bilayer**

[Notebook and physical model](cases/C/C05/C05.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-c05) · [Cutoff charts](BENCHMARK_REPORT.md#cutoff-c05)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 9/9 | 9 | 9/9 | 9 | 0.000137 | 0.00058 | 0.0498 |
| torcwa | 9/9 | 9 | 9/9 | 9 | 3.47e-14 | 1.39e-13 | 1.92e-11 |
| grcwa | 9/9 | 9 | 9/9 | 9 | 4.94e-14 | 1.7e-13 | 4.69e-11 |
| spectra | 9/9 | 9 | 9/9 | 9 | 3.54e-14 | 8.62e-14 | 1.46e-11 |

Near-field evidence: PASS at the nominal excitation only; see the integrated near-field table.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 7 | 448 | 1 | 9 | 9 | — | — | — |
| torcwa | native | 7 | 448 | 1 | 9 | 9 | — | — | — |
| grcwa | native | 7 | 448 | 1 | 9 | 9 | — | — | — |
| lumerical | 3D rectangular CAD | 7 | 448 | 1 | 9 | 9 | — | — | — |
| spectra | native | 7 | 448 | 1 | 9 | 9 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| torcwa | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| grcwa | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| spectra | 0, 1, 2, 3, 4, 5, 6, 7, 8 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |

Certified settings at compared points (half-order / grid)

| Point | Common evidence | meent | torcwa | grcwa | spectra | Lumerical |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Full | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 |
| 1 | Full | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 |
| 2 | Full | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 |
| 3 | Full | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 |
| 4 | Full | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 |
| 5 | Full | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 |
| 6 | Full | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 |
| 7 | Full | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 |
| 8 | Full | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 | 7 / 448 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / wavelength_nm=1300.0 |
| 1 | variant=nominal / wavelength_nm=1550.0 |
| 2 | variant=nominal / wavelength_nm=1800.0 |
| 3 | variant=quarter_shift / shift_nm=175 / wavelength_nm=1300.0 |
| 4 | variant=quarter_shift / shift_nm=175 / wavelength_nm=1550.0 |
| 5 | variant=quarter_shift / shift_nm=175 / wavelength_nm=1800.0 |
| 6 | variant=half_shift / shift_nm=350 / wavelength_nm=1300.0 |
| 7 | variant=half_shift / shift_nm=350 / wavelength_nm=1550.0 |
| 8 | variant=half_shift / shift_nm=350 / wavelength_nm=1800.0 |

![C05 geometry](results/figures/C05/geometry.png)

</details>

### C06

**First-order dielectric grating**

[Notebook and physical model](cases/C/C06/C06.ipynb) · [Far-field charts](BENCHMARK_REPORT.md#far-c06) · [Cutoff charts](BENCHMARK_REPORT.md#cutoff-c06)

| Solver vs Lumerical | Power pairs | Power passes | Full pairs | Full passes | Max Δpower | Max complex-amplitude difference | Max phase Δ (deg) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| meent | 2/2 | 2 | 2/2 | 2 | 0.000179 | 0.000731 | 0.353 |
| torcwa | 2/2 | 2 | 2/2 | 2 | 3.95e-07 | 0.000133 | 0.235 |
| grcwa | 2/2 | 2 | 2/2 | 2 | 3.95e-07 | 0.000133 | 0.235 |
| spectra | 2/2 | 2 | 2/2 | 2 | 3.95e-07 | 0.000133 | 0.235 |

Near-field evidence: NOT_STUDIED.

<details>
<summary>Settings, unresolved points and geometry</summary>

| Solver | Mode | Reported half-order | Grid | Slices | Power certified | Fully certified | Unresolved point (axis) | Max amplitude change in unresolved refinement | Solver error at point |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| meent | native | 9 | 768 | 1 | 2 | 2 | — | — | — |
| torcwa | native | 9 | 768 | 1 | 2 | 2 | — | — | — |
| grcwa | native | 9 | 768 | 1 | 2 | 2 | — | — | — |
| lumerical | 3D rectangular CAD | 9 | 768 | 1 | 2 | 2 | — | — | — |
| spectra | native | 9 | 768 | 1 | 2 | 2 | — | — | — |

| Solver vs Lumerical | Power point indices | Full point indices |
| --- | --- | --- |
| meent | 0, 1 | 0, 1 |
| torcwa | 0, 1 | 0, 1 |
| grcwa | 0, 1 | 0, 1 |
| spectra | 0, 1 | 0, 1 |

Certified settings at compared points (half-order / grid)

| Point | Common evidence | meent | torcwa | grcwa | spectra | Lumerical |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | Full | 9 / 768 | 9 / 768 | 9 / 768 | 9 / 768 | 9 / 768 |
| 1 | Full | 9 / 768 | 9 / 768 | 9 / 768 | 9 / 768 | 9 / 768 |

| Point | Excitation |
| --- | --- |
| 0 | variant=nominal / wavelength_nm=633.0 |
| 1 | variant=nominal / wavelength_nm=650.0 |

![C06 geometry](results/figures/C06/geometry.png)

</details>

## Conclusion

**Far-field agreement is supported across the published cases; local-field accuracy requires its own convergence evidence.**

Near-field evidence covers 6/16 cases at one nominal excitation each; 6 selected configurations pass their stated criteria. B01/C01/C05 use native Laurent fields; B05 requires Li factorization and continuous-Dx reconstruction, while its native Laurent control remains unverified. Far-field agreement alone does not establish local field accuracy. These results do not certify all solvers, all sweep points or all material-boundary traces.

| Group | Possible pairs | Power pairs | Power passes | Full pairs | Full passes |
| --- | --- | --- | --- | --- | --- |
| A | 108 | 108 | 108 | 108 | 108 |
| B | 112 | 112 | 112 | 112 | 112 |
| C | 100 | 100 | 100 | 100 | 100 |

Of 320 possible pairs in the recorded solver cohort, 320 qualify for power comparison and 320 qualify for the full comparison. 320 power pairs and 320 full pairs meet their agreement tolerances.

Cases passing every comparison with their original solver modes are A01, A02, A03, A04, B01, B03, B04, B06, C01, C02, C03, C04, C05, C06.

In class C, the recorded solver cohort qualifies at 25/25 points for power and 25/25 points for power, complex amplitude, and phase together.

Cases passing every comparison with the indicated Li adapters are B02, B05.
