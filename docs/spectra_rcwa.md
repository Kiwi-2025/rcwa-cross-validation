# SPECTRA-RCWA integration

**Calculation status: 待测试 / Pending testing for A01–A04, B01–B06 and C01–C06.**
The adapter, CLI registration, study integration and notebook cells have been added.
No solver runs, convergence studies, unit tests, timings or memory measurements were
performed for this integration. Existing benchmark conclusions apply to meent,
torcwa and grcwa against Lumerical, using the published settings.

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
  `cos_degree=8` and `cos_theta=1.0`. Numerical accuracy remains unverified.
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

## Commands for later validation

These commands are provided for a future run; they were **not executed** for this
integration. Start with planar and convention checks before expensive refinements.

```powershell
& .\.venv\Scripts\python.exe -m pytest tests/test_spectra.py -q
& .\.venv\Scripts\rcwa-cv.exe run A/A01 --solvers spectra --representative
& .\.venv\Scripts\rcwa-cv.exe converge B/B01 --solvers spectra,lumerical --representative
& .\.venv\Scripts\python.exe -m rcwa_cv.validation.study --group C --solver spectra
& .\.venv\Scripts\rcwa-cv.exe benchmark
```

`run`/`converge` write local `.runs/` artifacts. A quick run is not periodic
convergence evidence. `benchmark` includes all registered solvers and requires
their dependencies plus licensed Lumerical. Historical B evidence is not reused
as a complete solver cohort when it lacks SPECTRA-RCWA.

Published data keep the original solver samples intact. Missing frameworks are
listed under `pending_solvers` in `results/benchmark.json`, with `results: null`.
Report and notebook tables label them **待测试 / Pending testing**; they contribute
no numerical metrics or existing coverage counts. Class C retains its recorded
joint solver cohort until SPECTRA-RCWA samples are published, then includes it in
the joint convergence gate. Notebook Run All skips its untested sweep without
importing the optional runtime. Run a study explicitly to establish new evidence.
