# B01 Rayleigh diagnostics

This opt-in study is separate from the published benchmark. With the project installed, prepare inputs from the repository root using

```powershell
python -m rcwa_cv.validation.rayleigh
```

This writes a plan and 60 standalone LSF files under `.runs/rayleigh/` without loading either solver. The scripts use absolute MAT output paths. Regenerate after moving the folder. Each script clears the current layout, so use an empty FDTD document.

For a future calculation, install the spectra extra and configure LUMAPI_PATH as in the main README. Use one of these workflows.

- Add `--run` to prepare inputs and execute both solvers via Python.
- Alternatively, execute all LSF files listed in plan.json in Lumerical, then add `--import-mat` to load their native results via lumapi and run SPECTRA-RCWA.

Use the same `--order`, `--grid` and `--output` for export and import. Defaults are x half-order 16 and 512 x samples. Use separate folders for convergence studies. Repeating a run in the same folder replaces matching files.

## Measurements

For normal incidence, the cutoff wavelength is the port index times the period divided by the absolute diffraction order. B01 has T ±2 at 750 nm, R ±1 at 1000 nm and T ±1 at 1500 nm. Sample both sides at 1, 0.1, 0.01 and 0.001 nm. Exact grazing is excluded because unit-flux normalization becomes singular. SPECTRA-RCWA retains zero Rayleigh nudge.

Each point JSON uses [s, p] for polarization pairs and port 0 for R, 1 for T. The signed balance is R + T − 1. Compare native totals, summed orders and amplitude-derived powers using the recorded consistency errors. SPECTRA derives totals from amplitudes. Lumerical also supplies native totals. The propagation mask comes from the shared analytical dispersion relation, so zero power on the evanescent side is enforced by normalization.

Reciprocity compares power efficiencies for the decoupled polarizations of this 1D grating. Check T0 at every wavelength and the negative threshold order m on the propagating side. Launch the reciprocal beam with transverse wavevector −mG, so order m returns to normal. Mirror the stack in z and swap half-spaces for transmission. Reflection uses the original stack. This tests selected channels only. At finite truncation the reciprocal inputs can sample different physical wavevector ranges.

Inspect absolute reciprocity residuals, both threshold orders, solver errors and matched power differences. A missing reverse result is reported as an error. Process success indicates execution only. Repeat with higher order and finer sampling before drawing accuracy conclusions.
