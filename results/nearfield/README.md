# Near-field and independent absorption pilot

Measured on Linux-5.15.0-128-generic-x86_64-with-glibc2.35. Scope: grcwa native Laurent near-field study; nominal points only.

Only nominal excitation points are studied. This is separate from the far-field benchmark; passing far-field results do not certify these near fields. The companion [torcwa GPU comparison](CROSS_FRAMEWORK.md) checks agreement of internal E/H at matching physical probes and numerical settings.

| Case | Max volume vs 1-R-T error | Max layer volume vs flux error | Max tangential jump | Order E/H converged | Material mesh E/H converged | Integration and mesh absorption converged | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A02 | 1.11e-16 | 2.22e-16 | 4.08e-16 | True | True | True | PASS |
| A04 | 5.9e-17 | 1.04e-17 | 8.09e-16 | True | True | True | PASS |
| B01 | 1.44e-15 | 1.67e-15 | 3.95e-15 | False | True | True | UNVERIFIED |
| B05 | 0.000986 | 0.000986 | 1.1e-14 | False | False | False | UNVERIFIED |
| C01 | 2.01e-06 | 2.01e-06 | 9.21e-16 | False | True | True | UNVERIFIED |
| C05 | 8.88e-15 | 1.22e-15 | 8.89e-14 | False | True | True | UNVERIFIED |

![Absorption balance and near-field order refinement](convergence.png)

`study.json` contains both s/p inputs, per-layer volume and flux absorption, every horizontal interface residual, and separate order/material-grid/transverse-quadrature/depth-quadrature refinements. `*-fields.npz` stores complex E/H at fixed physical probes for every configuration; the axes are configuration, input s/p, layer/height, point, E/H, Cartesian component. The z samples in each layer are 1/4, 1/2 and 3/4 of its thickness. `boundary_band` marks probe cells adjacent to a material change on the fixed probe grid.

UNVERIFIED means at least one stated convergence or balance criterion failed. Thresholds were not relaxed. A small tangential residual checks the solved horizontal-interface algebra; it does not establish accuracy at lateral material edges. Lossless cases provide field and boundary controls; their zero loss integral alone is not an absorption accuracy check.

See [method, normalization and limitations](../../docs/nearfield.md).
