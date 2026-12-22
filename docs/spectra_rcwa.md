# SPECTRA-RCWA integration

[Far-field results](../BENCHMARK_REPORT.md#2-far-field-results) · [Settings](../TECHNICAL_APPENDIX.md#spectra-rcwa-gpu-validation)

Coverage here refers to the original far-field study. The Rayleigh GPU slots remain open.

**GPU validation completed on 2026-12-09: 16 cases, 80/80 fully converged points and 80/80 passing comparisons against Lumerical.**

Runs used SPECTRA-RCWA 1.6.2, Python 3.11.18, PyTorch 2.8.0+cu126 and CUDA 12.6 on an NVIDIA GeForce RTX 3090 under Linux. Calculations used complex128 with TF32 disabled. All 45 repository tests passed after adding Li-operator, grid-policy and publication checks.

The original meent, torcwa, grcwa and Lumerical samples are preserved. SPECTRA was compared with their published Lumerical reference rather than a new Lumerical run on the server. All 320 comparisons in the combined cohort pass. The largest SPECTRA differences are 1.27e-5 in power, 1.54e-4 in complex amplitude and 0.235 degrees in eligible phase.

B02 and B05 use upstream Li factorization in the primary rows, with two successive Fourier and grid checks. Their original Laurent runs did not meet all refinement targets at the tested limits; these results remain under `native_solvers.spectra`. B04's first three points received additional Fourier and slice checks, including a 96/128/192-slice bracket at 620 nm. No acceptance threshold was relaxed.

## Dependency and device

The integration targets [SPECTRA-RCWA 1.6.2](https://github.com/hyoseokp/SPECTRA-RCWA),
reviewed at upstream commit `3f5bf345f5726ce2e7c45cb49b48533ac6163933`.
Its MIT-licensed implementation remains an optional external dependency.

```powershell
uv pip install --python .venv\Scripts\python.exe -e '.[spectra]'
$env:RCWA_SPECTRA_DEVICE = 'cpu'  # or cuda:0 with CUDA-enabled PyTorch
```

The Windows setup script includes the `spectra` extra alongside CUDA PyTorch.
Without an explicit device, the adapter selects CUDA when available and otherwise
CPU. `spectra_device` in `configs/local.yaml` configures this independently of
torcwa's `device`. CUDA execution selects the requested device for the call.

## Numerical mapping

- Solver key: `spectra`; adapter: `rcwa_cv.solvers.spectra_rcwa`.
- Precision: complex128, TF32 disabled during the call and restored afterwards.
  The adapter uses torch algebra without requesting MAGMA or the complex64 kernels.
- Propagation: upstream's eigendecomposition-free `entire` route, with
  `cos_degree=8` and `cos_theta=1.0`. The published GPU study verifies this configuration at the recorded points.
- Materials: all case permittivities are preserved in convolution matrices;
  homogeneous layers use `uniform_block`. This includes absorbing films, sliced
  trapezoids, sinusoidal index samples and layers with different material pairs.
  The adapter uses the pinned version's `_econv_of` helper for these matrices.
- Fourier basis: rectangular `(Mx, My)`, with `(0, 0)` for planar cases and
  `My=0` for one-dimensional gratings. Each raster axis must have at least
  `4*half_order+1` samples; insufficient grids fail explicitly.
- Default factorization: Laurent, matching torcwa/grcwa's default material
  operator. `li_factorization=True` exposes the upstream Li rule through the
  existing study mode for a single patterned 1D layer at normal incidence.
  `exact_shapes=True` accepts the shared exact 2D Fourier coefficients as a
  separate mode. These modes require their own convergence evidence.
- Lengths: repository nanometers become upstream micrometers; wavelengths stay
  in nanometers. `Ray.reference_index=sqrt(epsilon_incident)` preserves the angle
  in the incident medium, including reverse incidence and B06.
- Frequency: `rayleigh_nudge=0.0` disables the upstream frequency offset.
  A local `geometry` override corrects the inherited truncated pi in `omega`
  to the benchmark's full-precision `2*pi/lambda`; detector synthesis is unused.
- Fields: `stack_field(return_top=True)` yields the transmitted field and total
  top field. Reflection subtracts the incident field. The native input columns
  are converted to the repository's s/p basis; midpoint FFT phase is removed
  before `result_from_xy` supplies the common output basis and power normalization.
  The reference planes are the top and bottom of the physical stack.

## Reproduce the GPU study on Linux

Keep the original `results/benchmark.json` as the reference cohort. A licensed Lumerical installation is not needed to add independently converged SPECTRA results to that existing dataset.

```bash
uv venv --python 3.11
uv pip install --python .venv/bin/python -e '.[cuda,spectra,dev]' --torch-backend cu126
source .venv/bin/activate
export CUDA_VISIBLE_DEVICES=0 RCWA_SPECTRA_DEVICE=cuda:0 MPLBACKEND=Agg
python -m pytest -q
for group in A C B; do
  python -m rcwa_cv.validation.study --group "$group" --solver spectra --cache .runs/spectra-study
done
python -m rcwa_cv.validation.b_followup --solver spectra --cache .runs/spectra-followup
python -m rcwa_cv.validation.spectra_publish --cache .runs/spectra-study --followup-cache .runs/spectra-followup
```

The B study filters its grid sequence so every independent order/grid combination satisfies `grid >= 4 * max(order_sequence) + 1`. Publication validates case definitions, point coordinates, CUDA precision and software versions before merging. It preserves the historical cohort and retains native rows when Li follow-ups replace primary rows. Case C then requires convergence from all five recorded solvers at the same observable level.

`benchmark` remains the full local recomputation workflow, including licensed Lumerical. A quick run is an execution check and supplies no periodic convergence certificate. Notebook Run All now reruns the published SPECTRA settings, with the recorded numerical mode at each eligible point.

## Timing and memory

Samples store wall time for individual settings; this is not the total cost of searching for convergence. GPU peak allocated memory is stored where measured, including A/C samples and the new B follow-up samples. Historical native B samples without this measurement are not assigned inferred memory values. SPECTRA and the original cohort ran on different hardware and CUDA builds, so the report makes no cross-solver speed claim.
