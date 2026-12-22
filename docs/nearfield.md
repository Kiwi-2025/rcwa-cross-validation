# Near fields, local absorption and boundary conditions

The first study uses grcwa 0.1.2 on the CPU and torcwa 0.1.4.2 on CUDA, with
matched native Laurent material operators and complex128 fields, on nominal
A02, A04, B01, B05, C01 and C05 points. It is an
integrated validation domain in the same benchmark. Its coverage is recorded
separately from the far-field sweep and does not expand that sweep's certification.
See [server measurements](../results/nearfield/README.md) and
[cross-framework internal fields](../results/nearfield/CROSS_FRAMEWORK.md).

The authoritative combined view is [the technical appendix](../TECHNICAL_APPENDIX.md#validation-domains).
`results/benchmark.json` stores `validation_domains` and a `near_field` evidence
record for each case. Missing near-field cases are `NOT_STUDIED`; combined coverage
is `PARTIAL_SCOPE`. B05's native control remains independently visible and its
reconstructed fields do not inherit the native mode's cross-framework comparison.

```bash
rcwa-cv benchmark --reuse-published    # assemble and verify saved evidence
rcwa-cv benchmark --domain near-field # recompute only the near-field domain
rcwa-cv benchmark                     # recompute both domains
```

The [higher-order follow-up](../results/nearfield/followup/README.md) retains
the pilot evidence and uses checkpointed order ladders with two successive
passing changes, followed by independent material-grid and xy/z quadrature
checks. It applies the same numerical thresholds to the original fixed probes.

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

## Higher-order and reconstructed normal fields

The follow-up extends the native Laurent calculation separately from the pilot.
It evaluates the spatial midpoint absorption quadrature through an FFT of the
sampled physical loss, followed by a quadratic form in the Fourier fields.
This is algebraically identical to the explicit spatial sum, as verified by
tests at oblique incidence and nonzero azimuth. It avoids synthesizing large
transverse field arrays at every integration depth. No flux or native volume
integral is used to calculate absorption.

B05 additionally has a distinct 1D Li inverse-rule mode. Its normal electric
component is reconstructed from the continuous displacement Dx divided by the
physical local permittivity, following equation (4) of the cited paper.
The stored displacement variable is Dx/epsilon0, consistent with relative permittivity.
Other E components and H retain their native Fourier reconstruction. Absorption
uses the local weight Im(eps)/|eps|^2 for |Dx|^2, plus Im(eps) for the tangential
electric components. The raw Li electric-field absorption is also retained as
a control. Independent tests compare R/T to the existing Li far-field adapter
and check the reconstructed volume loss against the exterior energy deficit.

These are different numerical modes, not interchangeable convergence claims.
The horizontal-interface residuals check the native Fourier solution; they do
not certify corrected point traces at interface corners. The original bulk
and boundary-band diagnostics, including changes exceeding 1% in a boundary
band, remain visible even if the global 1% criterion passes. Passing means
only the stated fixed-probe criteria passed, not convergence in a maximum norm.
The global relative L2 norms pool the two incident polarizations and all fixed
interior probes, as in the original pilot.

```bash
bash scripts/run_nearfield_followup.sh
python -m rcwa_cv.validation.nearfield_followup --case B05 --li --output .runs/nearfield-li
python -m pytest -q --junitxml=.runs/nearfield-followup-tests.xml
python -m rcwa_cv.validation.nearfield_followup_cross
python -m rcwa_cv.validation.nearfield_publish
rcwa-cv benchmark --reuse-published
```

The initial raw native run is followed by the separate Li run. Checkpoint
identity validates the case, settings, quadrature and field-evaluation source
hashes; extending the order ladder may reuse identical measurements.
Final native B01/C01/C05 settings are also compared with torcwa GPU internal
fields at the same probes. This additional check excludes the separate B05
Li reconstruction mode and does not replace the field-convergence criteria.

## Reproduce

```bash
cd /data/rcwa/rcwa-cross-validation
source .venv/bin/activate
python -m pytest tests/test_nearfield.py -q
rcwa-cv benchmark --domain near-field
```

Published results were recomputed on the Linux server and reside in
`results/nearfield`. The grcwa integration stage requires grcwa, NumPy, SciPy,
matplotlib and pytest; the torcwa comparison additionally requires CUDA PyTorch
and torcwa. No Lumerical installation is required. The server test summary is
stored alongside the measurements; local exploratory outputs are not published.
