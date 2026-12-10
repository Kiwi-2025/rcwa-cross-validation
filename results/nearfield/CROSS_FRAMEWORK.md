# Internal-field comparison between frameworks

torcwa GPU and grcwa CPU use identical Laurent material sampling, rectangular harmonics, source electric amplitudes, physical probe positions and phase origins. Agreement of the discrete solutions is separate from Fourier convergence.

| Case | Relative E difference | Relative H difference | Status |
| --- | --- | --- | --- |
| A02 | 2.28e-16 | 2.01e-16 | PASS |
| A04 | 3.02e-16 | 2.43e-16 | PASS |
| B01 | 3.49e-14 | 2.52e-14 | PASS |
| B05 | 7.08e-13 | 1.81e-13 | PASS |
| C01 | 5.14e-14 | 1.39e-14 | PASS |
| C05 | 4.45e-14 | 1.99e-14 | PASS |

See `cross-framework.json` for GPU provenance and separate bulk/boundary-band metrics.
