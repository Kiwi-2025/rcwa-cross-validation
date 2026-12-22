# RCWA Cross-Validation

How closely do open-source RCWA solvers reproduce Lumerical results, and what happens when a diffraction order closes? This repository compares meent, grcwa, torcwa and SPECTRA-RCWA with Ansys Lumerical across planar films, one-dimensional gratings and two-dimensional arrays.

**If you have some cases that are not included in this repository, feel free to open a PR or an issue! Any suggestion is also welcomed!!**

**[Read the report](BENCHMARK_REPORT.md)** · [Browse the models](cases/README.md) · [Download 864 charts](results/rayleigh_cpu/all_points.zip) · [Open the viewer file](results/rayleigh_cpu/index.html)

## Read by question

| Chapter | What to look for |
| --- | --- |
| [1 · Computational cases](BENCHMARK_REPORT.md#1-computational-cases) | Choose a structure, check the scan bounds and open its notebook. |
| [2 · Far-field results](BENCHMARK_REPORT.md#2-far-field-results) | All 320 solver–reference pairs across 80 excitations passed the published power and complex-field checks. |
| [3 · Rayleigh observations](BENCHMARK_REPORT.md#3-rayleigh-observations) | Follow 44 cutoff groups across 12 periodic cases. The 352-point CPU sweep includes meent, grcwa and Lumerical. The two GPU slots are pending. |
| [4 · Convergence analysis](BENCHMARK_REPORT.md#4-convergence-analysis) | Examine the acceptance criteria and five targeted checks of order, mesh, slicing and material treatment. |

## Start with one case

[B02, the high-contrast grating](BENCHMARK_REPORT.md#far-b02), shows why the two studies answer different questions. The original far-field points passed with the documented numerical modes. Near the [525 nm cutoff](BENCHMARK_REPORT.md#cutoff-b02), the p-polarized reflectance depends strongly on Fourier order. This cutoff is outside the original wavelength band.

![B02 at 524.999 nm with p polarization](results/rayleigh_cpu/rayleigh/B02_p.png)

The chart shows one sample. Each report entry includes s and p charts. Download the viewer HTML and open it locally to change the case, sampling point or polarization and compare absolute differences. Empty positions indicate uncomputed results.

## Data and reproduction

- [Results index](results/README.md) links the numerical records, plots and independent near-field evidence.
- [Technical appendix](TECHNICAL_APPENDIX.md) lists software versions, paired comparisons and solver settings.
- [Setup and reproduction](docs/reproduction.md) covers local runs, notebooks and report generation.
- [Comparison conventions](docs/conventions.md) and [Rayleigh sampling](docs/rayleigh.md) define the measured quantities.

Contributions are welcome. To propose a case, include the geometry, material model, excitation range and observables in an issue or pull request.

## License

The project's original benchmark materials, including the reports, case models, figures, data, and reproduction code, are available under the [MIT License](LICENSE). Third-party software and materials retain their respective licenses.

## Open-source solver repositories

- [meent](https://github.com/kc-ml2/meent) — A Python RCWA package with NumPy, JAX, and PyTorch backends for electromagnetic simulation and gradient-based optimization.
- [torcwa](https://github.com/kch3782/torcwa) — A PyTorch RCWA solver with GPU acceleration and automatic differentiation for optical simulation and inverse design.
- [grcwa](https://github.com/weiliangjinca/grcwa) — A Python RCWA implementation with automatic differentiation for optimizing periodic photonic structures.
- [SPECTRA-RCWA](https://github.com/hyoseokp/SPECTRA-RCWA) — A PyTorch RCWA solver that propagates fields without eigendecomposition, with GPU batching and adjoint gradients for periodic layered structures.
