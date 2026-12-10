# Higher-order near-field follow-up

Under the stated fixed-probe criteria, 4/4 selected case/mode combinations pass: native Laurent for B01/C01/C05 and Li/continuous-Dx reconstruction for B05. The native B05 control remains UNVERIFIED.

Nominal points and the original fixed physical probes are retained. Thresholds remain 1% in global E/H changes, 1e-3 in volume/flux absorption balance, 2.5e-4 in absorption refinement and 1e-7 in horizontal native tangential residuals. Two successive Fourier refinements must pass. Physical checks cover the final three orders and independent material/xy/z refinements.

| Case | Mode | Final half-order | Last relative E change | Last relative H change | Max absorption error | Status |
| --- | --- | --- | --- | --- | --- | --- |
| B01 | native | 128 | 0.00984 | 0.00023 | 1.21e-12 | PASS |
| B05 | native | 512 | 0.287 | 0.00123 | 0.000102 | UNVERIFIED |
| C01 | native | 15 | 0.0091 | 0.000315 | 2.06e-14 | PASS |
| C05 | native | 13 | 0.00836 | 0.000399 | 2.11e-15 | PASS |
| B05 | li | 512 | 0.00189 | 9.93e-06 | 2.96e-09 | PASS |

![Higher-order field changes](convergence.png)

The original [pilot](../README.md) remains unchanged. Native means the direct Fourier/Laurent reconstruction. The Li mode uses the 1D inverse rule and reconstructs Ex from continuous Dx divided by the physical permittivity [following Weismann et al.](https://arxiv.org/abs/1507.06364). It is a different numerical mode; a successful Li result does not certify the unresolved native Laurent mode. Horizontal boundary residuals test the native Fourier solution, not corrected point traces at interface corners.

The FFT absorption quadrature is algebraically equivalent to the explicit spatial midpoint sum. It samples the physical local loss independently of the solver material convolution. See `summary.json` for per-polarization/per-layer balance, bulk and boundary-band changes, settings, tests and provenance. Each mode directory contains every saved field measurement for reproduction.

The final native settings of B01, C01 and C05 are also checked against torcwa GPU internal fields at the same physical probes, with a relative tolerance of 1e-6. See `native/cross-native.json`. This GPU check does not cover the separate B05 Li reconstruction mode.
