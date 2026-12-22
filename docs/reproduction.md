# Reproducing the benchmark

[Report](../BENCHMARK_REPORT.md) · [Software versions](../TECHNICAL_APPENDIX.md#software) · [Rayleigh CPU workflow](../results/rayleigh_cpu/README.md)

## Read or rebuild from saved evidence

Open the [offline viewer](../results/rayleigh_cpu/index.html) locally to inspect the published charts without a solver. With the project installed, run `rcwa-cv report --published` from the repository root to regenerate the main report and technical appendix. This also refreshes the published dataset and far-field figures. The Rayleigh chapter reads the saved diagnostic exports. Use the CPU workflow above to replace those exports.

## Run the benchmark

On Windows, install [uv](https://docs.astral.sh/uv/), use a compatible NVIDIA driver, and install and license Ansys Lumerical FDTD. Run the setup once and then run the benchmark from the repository root:

```powershell
& .\scripts\setup_windows.ps1
& .\.venv\Scripts\rcwa-cv.exe benchmark
```

`benchmark` now runs both far-field and near-field validation domains. Use
`benchmark --domain far-field` or `benchmark --domain near-field` to recompute
one domain. Use `benchmark --reuse-published` to validate the saved evidence
and rebuild the far-field and near-field records and rebuild both report files without running any solver.
Near-field checkpoints default to `.runs/nearfield-followup` and `.runs/nearfield-li`;
`--nearfield-cache` changes their parent directory. Near-field reproduction
requires grcwa and CUDA-enabled torcwa; the full far-field run also requires Lumerical.

The benchmark verifies the planar reference, refines the periodic calculations, and updates the report, figures, and single dataset. It resumes A and C from the local convergence cache and reuses the published B evidence when the case definitions and solver versions match. To recompute all three groups from scratch, use `benchmark --fresh-b --cache .runs/full-rebuild` with a new cache directory. The setup installs CUDA PyTorch, SPECTRA-RCWA and Jupyter. Future `benchmark` runs include SPECTRA-RCWA; B evidence missing that solver is recomputed instead of being reused as a complete cohort. For a nonstandard Lumerical installation, set `lumapi_path` in `configs/local.yaml` using [the example](../configs/local.example.yaml).

To repeat the targeted B02, B04, and B05 refinements against the current benchmark, run the following from the repository root. The first command can resume from saved samples and supports `--case`, `--solver`, and zero-based `--point` selections.

```powershell
& .\.venv\Scripts\python.exe -m rcwa_cv.validation.b_followup
& .\.venv\Scripts\python.exe -m rcwa_cv.validation.b_followup --publish
```

Class C uses representative two-dimensional structures with shallow patterns and moderate material contrast. Each point requires two successive Fourier checks and an independent grid check before it can enter the joint comparison for its recorded solver cohort. C06 checks the two transverse Fourier axes separately. Use the following commands to recompute or publish the class C evidence.

```powershell
& .\.venv\Scripts\python.exe -m rcwa_cv.validation.study --group C
& .\.venv\Scripts\python.exe -m rcwa_cv.validation.study --publish
```

## Explore or reproduce a single case

Each case contains `case.yaml`, a Jupyter notebook, and Lumerical `model.fsp` and `model.lsf` files. The notebook starts with the mathematical model, physical scenario, and possible applications. It displays each solver's reported settings for every point, then reruns and compares the observables supported by the convergence evidence. Open the native model to inspect the first excitation point. The class C native models use the reported Lumerical settings for that point. Run the reconstruction script in a **new unsaved FDTD document** because it clears the current layout.

```powershell
& .\.venv\Scripts\jupyter-lab.exe
& .\.venv\Scripts\rcwa-cv.exe run B/B01
& .\.venv\Scripts\rcwa-cv.exe converge C/C02 --profile pilot --representative
& .\.venv\Scripts\rcwa-cv.exe report --run <run_id>
& .\.venv\Scripts\rcwa-cv.exe report --published
& .\.venv\Scripts\python.exe -m pytest -q
```

Individual runs, temporary files, and manually exported Lumerical scripts use the local `.runs/` directory. Use `report --published` to regenerate the unified report and figures from `results/benchmark.json`. The individual `report --run` command only compares points with recorded convergence evidence on both sides.

To export a different sweep point or add a manually computed point to an individual run, use the same zero-based index:

```powershell
& .\.venv\Scripts\rcwa-cv.exe export-lumerical C/C02 --point 2
& .\.venv\Scripts\rcwa-cv.exe import-lumerical --run <run_id> --point 2 --mat <path-to-rcwa_output.mat>
```
