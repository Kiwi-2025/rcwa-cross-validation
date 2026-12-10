# Near fields, local absorption and boundary conditions

The first study uses grcwa 0.1.2 on the CPU and torcwa 0.1.4.2 on CUDA, with
matched native Laurent material operators and complex128 fields, on nominal
A02, A04, B01, B05, C01 and C05 points. It is an
independent research dataset, not an extension of the certified far-field coverage.
See [server measurements](../results/nearfield/README.md) and
[cross-framework internal fields](../results/nearfield/CROSS_FRAMEWORK.md).

## Independent absorption

For exp(-i omega t), nonmagnetic isotropic materials and impedance-normalized
magnetic field h = Z0 H, the incident electric field has unit magnitude and
the incident normal flux is kz_inc/2 in units epsilon0*c. Thus

`A_volume = (2*pi/lambda)/kz_inc * sum_layers integral_z mean_xy(Im(eps)*|E|^2) dz`.

The study reconstructs all three electric components at physical-space sample
points, multiplies their squared magnitudes by the local material loss, and
integrates using transverse midpoint sampling and Gauss-Legendre depth quadrature.
It does not use 1-R-T, native volume-integral routines, or flux loss to construct
this value. Each layer is independently compared with its top-minus-bottom
Poynting flux, and their sum is compared with 1-R-T. No negative absorption or
small discrepancies are clipped. Lossless exterior media and mu=1 are assumed.

The grcwa source is set from H=k cross E for both unit-electric s and p inputs.
Lengths are nm; Fourier fields retain Bloch phase. The midpoint material-FFT
translation is removed before evaluating common physical probes. H uses Z0 H,
so raw stored electric and magnetic numbers use compatible field units.

## Boundaries and convergence

At every horizontal interface, including exterior ones, tangential Ex/Ey and
Hx/Hy are evaluated at the same interface from each adjoining layer. Residuals
are relative L2 norms of their Fourier coefficients. Normal E is not required
to be continuous at dielectric jumps. Lateral interface boundary conditions
are not certified by this pilot.

Independent scalar planar interface equations also reconstruct internal E/H for
the planar controls. Tests compare these values with the native grcwa fields
at oblique incidence and nonzero azimuth, including a multilayer DBR.

Periodic cases use three Fourier settings, with two successive field-change
checks, while holding the material grid and integration sampling fixed. Separate
checks halve the material grid, transverse quadrature, or depth quadrature.
Internal complex E and H are compared on the same fixed 24-by-24 (or 24-by-1)
probe grid at three depths per layer. Both global relative L2 differences and
bulk/boundary-band differences are retained. The boundary band is a discrete
neighbor-material-change diagnostic, not an exact geometric boundary distance.

Pilot thresholds are 1e-3 for total and individual-layer absorption balance,
1e-7 for horizontal tangential residuals, 1% for E/H order and material-mesh
changes, and 2.5e-4 for absorption quadrature/material-mesh changes. These are
explicit pilot criteria, not a proof of convergence in any maximum norm.
The longitudinal geometry is fixed; B04 slice convergence is outside this pilot.

[Weismann, Gallagher and Panoiu (2015)](https://arxiv.org/abs/1507.06364)
describe slow near-field convergence and artificial oscillations at material
boundaries. This study measures the native truncated Fourier reconstruction;
it does not implement their improved near-field reconstruction. A good far-field
or integrated-energy result alone does not establish local field accuracy.
Periodic E/H comparisons between torcwa and grcwa use the same physical probes
and material/Fourier settings. Torcwa retains its full interior coupling matrices;
the compact far-field adapter is not used. Its midpoint-FFT origin is removed
by translating sample coordinates and restoring the incident Bloch phase.
Cross-framework tolerance is 1e-6 in relative E/H L2 norms, with bulk and boundary
bands also reported. Agreement of the matched discrete operators does not prove
order convergence. Independent analytic E/H reference values remain planar only.
Meent, SPECTRA-RCWA and Lumerical near fields are outside this first study.

## Reproduce

```bash
cd /data/rcwa/rcwa-cross-validation
source .venv/bin/activate
python -m pytest tests/test_nearfield.py -q
bash scripts/run_nearfield_linux.sh
```

Published results were recomputed on the Linux server and reside in
`results/nearfield`. The grcwa integration stage requires grcwa, NumPy, SciPy,
matplotlib and pytest; the torcwa comparison additionally requires CUDA PyTorch
and torcwa. No Lumerical installation is required. The server test summary is
stored alongside the measurements; local exploratory outputs are not published.
