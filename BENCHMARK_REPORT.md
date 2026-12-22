# RCWA cross-validation

[1 Cases](#1-computational-cases) · [2 Far field](#2-far-field-results) · [3 Rayleigh anomalies](#3-rayleigh-observations) · [4 Convergence](#4-convergence-analysis)

The far-field benchmark tests agreement after independent refinement. The Rayleigh sweep asks how the same periodic structures respond as diffraction channels close. Use the first study for pass counts and the second for sensitivity near a cutoff.

## 1 Computational cases

A planar stack has no lateral modulation, so its reflection and transmission can be checked against a thin-film calculation. A grating adds integer diffraction orders along one axis. A two-dimensional array adds a second order index, allowing multiple beams to close at once. Each bar sums the power of all propagating orders on one side of the structure.

Each case ID opens its notebook. The scan bounds describe the model definition. Chapter 2 uses selected excitations within those bounds. Chapter 3 holds the geometry and angle fixed and varies wavelength around analytically predicted cutoffs.

[Model files and geometry](cases/README.md) · [Conventions](docs/conventions.md) · [Download every chart](results/rayleigh_cpu/all_points.zip)

### A · Planar stacks

| Case | Period | Defined scan | Physical question | Results |
| --- | --- | --- | --- | --- |
| [A01](cases/A/A01/A01.ipynb) · Fresnel interface | Uniform | Incidence angle (°) 0–80 | Compare both incidence directions against Fresnel coefficients, including Brewster reflection and total internal reflection. | [Far field](#far-a01) |
| [A02](cases/A/A02/A02.ipynb) · Antireflection film | Uniform | Wavelength (nm) 400–800 | Check the reflection minimum and complex transmission against an independent thin-film calculation. | [Far field](#far-a02) |
| [A03](cases/A/A03/A03.ipynb) · DBR mirror | Uniform | Wavelength (nm) 1100–2000 | Check layer order, stopband and phase for eight quarter-wave dielectric pairs at a design wavelength of 1550 nm. | [Far field](#far-a03) |
| [A04](cases/A/A04/A04.ipynb) · Absorbing metal film | Uniform | Wavelength (nm) 1200–1800 | Check passive absorption and phase against the thin-film reference. The metal uses a fixed illustrative near-infrared permittivity. | [Far field](#far-a04) |

### B · One-dimensional gratings

| Case | Period | Defined scan | Physical question | Results |
| --- | --- | --- | --- | --- |
| [B01](cases/B/B01/B01.ipynb) · Binary dielectric grating | 1000 nm | Wavelength (nm) 505–1800 | Compare individual propagating orders and order cutoffs. Sample both sides of Rayleigh thresholds. | [Far field](#far-b01) · [Cutoff](#cutoff-b01) |
| [B02](cases/B/B02/B02.ipynb) · High-contrast grating | 700 nm | Wavelength (nm) 1200–1800 | Compare polarized reflectance, transmittance and phase for a subwavelength high-index grating. | [Far field](#far-b02) · [Cutoff](#cutoff-b02) |
| [B03](cases/B/B03/B03.ipynb) · Conical incidence | 1000 nm | Wavelength (nm) 700–1800 | Compare cross-polarized complex diffraction amplitudes for off-axis illumination of the B01 structure. | [Far field](#far-b03) · [Cutoff](#cutoff-b03) |
| [B04](cases/B/B04/B04.ipynb) · Trapezoidal grating | 1000 nm | Wavelength (nm) 510–1600 | Compare diffraction from an etched relief with independent Fourier and vertical slice refinement. | [Far field](#far-b04) · [Cutoff](#cutoff-b04) |
| [B05](cases/B/B05/B05.ipynb) · Wire-grid polarizer | 200 nm | Wavelength (nm) 1200–1800 | Compare polarized transmission, absorption and extinction for a metal wire-grid polarizer. | [Far field](#far-b05) · [Cutoff](#cutoff-b05) |
| [B06](cases/B/B06/B06.ipynb) · Volume index grating | 1000 nm | Incidence angle (°) 8–16 | Compare the Bragg angular response of a thick sinusoidal index grating in index-matched surroundings. | [Far field](#far-b06) · [Cutoff](#cutoff-b06) |

### C · Two-dimensional arrays

| Case | Period | Defined scan | Physical question | Results |
| --- | --- | --- | --- | --- |
| [C01](cases/C/C01/C01.ipynb) · Perforated absorbing film | 400 × 400 nm | Wavelength (nm) 650–780 | Compare reflection, transmission, and absorption in a thin perforated film on glass. | [Far field](#far-c01) · [Cutoff](#cutoff-c01) |
| [C02](cases/C/C02/C02.ipynb) · Perforated dielectric slab | 600 × 600 nm | Period / wavelength 0.42–0.54 | Compare broadband zero-order transmission and reflection from a thin suspended photonic-crystal slab below the first guided-mode phase-matching condition. | [Far field](#far-c02) · [Cutoff](#cutoff-c02) |
| [C03](cases/C/C03/C03.ipynb) · Dielectric cylindrical meta-atom | 300 × 300 nm | Radius (nm) 50–60 | Compare the amplitude and phase of a short, low-index cylindrical pillar on glass as its radius varies. | [Far field](#far-c03) · [Cutoff](#cutoff-c03) |
| [C04](cases/C/C04/C04.ipynb) · Shallow rotated nanofin | 400 × 400 nm | Rotation (°) 0–90 | Compare the zero-order Jones matrix and cross-polarized transmission as a shallow rectangular fin rotates. | [Far field](#far-c04) · [Cutoff](#cutoff-c04) |
| [C05](cases/C/C05/C05.ipynb) · Shifted dielectric bilayer | 700 × 700 nm | Wavelength (nm) 1300–1800 | Compare transmission amplitude and phase for two shallow dielectric patterns with a lateral offset. | [Far field](#far-c05) · [Cutoff](#cutoff-c05) |
| [C06](cases/C/C06/C06.ipynb) · First-order dielectric grating | 500 × 500 nm | Wavelength (nm) 633–650 | Compare the zero and signed first transmitted orders of a shallow dielectric pillar grating. | [Far field](#far-c06) · [Cutoff](#cutoff-c06) |

## 2 Far-field results

[1 Cases](#1-computational-cases) · [2 Far field](#2-far-field-results) · [3 Rayleigh anomalies](#3-rayleigh-observations) · [4 Convergence](#4-convergence-analysis)

**320 full comparisons pass across 80 excitations.** Each pair compares one open solver with Lumerical. Power covers R, T, absorption and propagating orders. Full comparisons also check complex amplitudes and eligible phases. Differences are absolute fractions unless marked as percentage points (pp).

The two charts under each case show the first published point, s then p. The surrounding statistics cover the entire case. Blue denotes meent, green grcwa, purple torcwa, coral SPECTRA-RCWA and yellow Lumerical. [All points](results/benchmark.json).

### Far A01

**Fresnel interface** · 14 points · [Settings](TECHNICAL_APPENDIX.md#a01) · [Index](#1-computational-cases)

Forward p reflection vanishes near 56.31°. In reverse, both polarizations reach total reflection at the sampled angles from 45° upward.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 4.0000–100.0000% · p 0.0000–100.0000% | 56/56 | 9.67e-14 | 1.59e-13 | 1.24e-11 |

![A01 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/A01_s.png)

![A01 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/A01_p.png)

### Far A02

**Antireflection film** · 5 points · [Settings](TECHNICAL_APPENDIX.md#a02) · [Index](#1-computational-cases)

The coating suppresses reflection at the 550 nm design wavelength for both polarizations.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 0.0000–1.2697% · p 0.0000–1.2697% | 20/20 | 1.52e-14 | 8.49e-15 | 2.16e-12 |

![A02 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/A02_s.png)

![A02 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/A02_p.png)

### Far A03

**DBR mirror** · 5 points · [Settings](TECHNICAL_APPENDIX.md#a03) · [Index](#1-computational-cases)

Reflectance peaks at the 1550 nm design point among the sampled wavelengths and falls below 50% at 2000 nm.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 6.1892–99.8341% · p 6.1892–99.8341% | 20/20 | 2.63e-13 | 1.38e-13 | 1.95e-11 |

![A03 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/A03_s.png)

![A03 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/A03_p.png)

### Far A04

**Absorbing metal film** · 3 points · [Settings](TECHNICAL_APPENDIX.md#a04) · [Index](#1-computational-cases)

Reflectance decreases across the sampled wavelengths. The balance 1 − R − T measures absorption in the metal.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 93.1228–96.3657% · p 93.1228–96.3657% | 12/12 | 1.55e-15 | 5.25e-15 | 3.04e-13 |

![A04 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/A04_s.png)

![A04 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/A04_p.png)

### Far B01

**Binary dielectric grating** · 4 points · [Settings](TECHNICAL_APPENDIX.md#b01) · [Index](#1-computational-cases) · [Cutoff results](#cutoff-b01)

At 1580 nm only the zero order propagates. The strong s and p split there persists after higher orders have closed.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 0.2313–24.0438% · p 1.1285–10.8794% | 16/16 | 0.000226 | 0.000816 | 0.159 |

![B01 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/B01_s.png)

![B01 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/B01_p.png)

### Far B02

**High-contrast grating** · 5 points · [Settings](TECHNICAL_APPENDIX.md#b02) · [Index](#1-computational-cases) · [Cutoff results](#cutoff-b02)

The grating reflects nearly all incident p power at 1650 nm. The shorter wavelengths in Chapter 3 probe a different diffraction regime.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 2.7617–50.2954% · p 60.8576–99.9996% | 20/20 | 1.3e-06 | 2.28e-06 | 0.000159 |

![B02 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/B02_s.png)

![B02 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/B02_p.png)

### Far B03

**Conical incidence** · 5 points · [Settings](TECHNICAL_APPENDIX.md#b03) · [Index](#1-computational-cases) · [Cutoff results](#cutoff-b03)

The conical setup mixes polarizations. The complex-amplitude comparison checks individual channels that total R and T combine.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 6.3908–13.2647% · p 2.1406–13.8576% | 20/20 | 0.000316 | 0.000615 | 0.45 |

![B03 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/B03_s.png)

![B03 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/B03_p.png)

### Far B04

**Trapezoidal grating** · 4 points · [Settings](TECHNICAL_APPENDIX.md#b04) · [Index](#1-computational-cases) · [Cutoff results](#cutoff-b04)

Both polarizations reflect less than 2% at all sampled points. The slice checks in Chapter 4 isolate sensitivity to the sloped sidewalls.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 0.6442–1.9283% · p 0.4869–1.9074% | 16/16 | 0.000325 | 0.00094 | 0.375 |

![B04 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/B04_s.png)

![B04 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/B04_p.png)

### Far B05

**Wire-grid polarizer** · 3 points · [Settings](TECHNICAL_APPENDIX.md#b05) · [Index](#1-computational-cases) · [Cutoff results](#cutoff-b05)

The wires reflect over 96% of s power throughout the sweep. For p incidence, reflection stays below 12%.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 96.2312–96.9885% · p 7.3718–11.9858% | 12/12 | 4.35e-06 | 2.47e-06 | 0.000384 |

![B05 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/B05_s.png)

![B05 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/B05_p.png)

### Far B06

**Volume index grating** · 7 points · [Settings](TECHNICAL_APPENDIX.md#b06) · [Index](#1-computational-cases) · [Cutoff results](#cutoff-b06)

Reflection remains below 0.01% across the angular sweep. Inspect the transmitted orders to see how the grating redistributes power.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 0.0029–0.0087% · p 0.0023–0.0054% | 28/28 | 5.95e-05 | 7.79e-05 | 0.00534 |

![B06 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/B06_s.png)

![B06 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/B06_p.png)

### Far C01

**Perforated absorbing film** · 3 points · [Settings](TECHNICAL_APPENDIX.md#c01) · [Index](#1-computational-cases) · [Cutoff results](#cutoff-c01)

The two polarizations have equal total reflectance to the displayed precision. Absorption accounts for the gap between R + T and unity.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 2.4310–2.9119% · p 2.4310–2.9119% | 12/12 | 0.00017 | 0.000493 | 0.137 |

![C01 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/C01_s.png)

![C01 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/C01_p.png)

### Far C02

**Perforated dielectric slab** · 3 points · [Settings](TECHNICAL_APPENDIX.md#c02) · [Index](#1-computational-cases) · [Cutoff results](#cutoff-c02)

Reflectance rises with normalized frequency across the three sampled points. The cutoff sweep extends beyond this range.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 2.5377–3.8548% · p 2.5377–3.8548% | 12/12 | 0.000275 | 0.00076 | 0.0437 |

![C02 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/C02_s.png)

![C02 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/C02_p.png)

### Far C03

**Dielectric cylindrical meta-atom** · 3 points · [Settings](TECHNICAL_APPENDIX.md#c03) · [Index](#1-computational-cases) · [Cutoff results](#cutoff-c03)

Increasing the pillar radius from 50 to 60 nm lowers reflectance for both input polarizations.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 2.7585–3.1215% · p 2.7585–3.1215% | 12/12 | 0.000175 | 0.000837 | 0.0982 |

![C03 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/C03_s.png)

![C03 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/C03_p.png)

### Far C04

**Shallow rotated nanofin** · 5 points · [Settings](TECHNICAL_APPENDIX.md#c04) · [Index](#1-computational-cases) · [Cutoff results](#cutoff-c04)

A 90° rotation exchanges the s and p reflectances. At 45° their totals coincide.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 3.1999–3.2970% · p 3.1999–3.2970% | 20/20 | 0.000217 | 0.000958 | 0.136 |

![C04 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/C04_s.png)

![C04 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/C04_p.png)

### Far C05

**Shifted dielectric bilayer** · 9 points · [Settings](TECHNICAL_APPENDIX.md#c05) · [Index](#1-computational-cases) · [Cutoff results](#cutoff-c05)

At each sampled wavelength the lateral shifts change total reflectance by less than 0.02 percentage points.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 3.3573–3.6055% · p 3.3587–3.6160% | 36/36 | 0.000137 | 0.00058 | 0.0498 |

![C05 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/C05_s.png)

![C05 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/C05_p.png)

### Far C06

**First-order dielectric grating** · 2 points · [Settings](TECHNICAL_APPENDIX.md#c06) · [Index](#1-computational-cases) · [Cutoff results](#cutoff-c06)

Both wavelengths admit first transmitted orders in air-to-glass illumination. Compare signed orders before interpreting the similar totals.

| Lumerical R | Power passes | Max Δpower | Max Δamplitude | Max Δphase (°) |
| --- | --- | --- | --- | --- |
| s 2.9861–3.0214% · p 2.9861–3.0214% | 8/8 | 0.000179 | 0.000731 | 0.353 |

![C06 published s polarization, reflectance and transmittance](results/rayleigh_cpu/published/C06_s.png)

![C06 published p polarization, reflectance and transmittance](results/rayleigh_cpu/published/C06_p.png)

## 3 Rayleigh observations

[1 Cases](#1-computational-cases) · [2 Far field](#2-far-field-results) · [3 Rayleigh anomalies](#3-rayleigh-observations) · [4 Convergence](#4-convergence-analysis)

The 12 periodic cases cover 44 cutoff groups. At each cutoff we sample ±1, ±0.1, ±0.01 and ±0.001 nm. Exact grazing is excluded. Of 352 forward points, 280 lie outside the original bands and test numerical behavior with fixed permittivities. The 108 reverse jobs in B01, B02 and B04 check Lumerical reciprocity separately. [Sampling method](docs/rayleigh.md).

The CPU sweep uses half-order 16 in 1D or 3 per axis in 2D and 512 grid samples per periodic axis. B04 uses 16 slices. The mean absolute gap weights both polarizations and R and T equally. Blank GPU slots are unmeasured and excluded. [Forward data](results/rayleigh_cpu/comparison.csv).

**Lumerical checks.** The largest energy or passivity residual is 2.22e-10. For B05 and C01 the check allows absorption and flags only excess outgoing power. The largest reciprocal power differences are 6.88e-14 for zero-order transmission and 0.000178 for the selected nonzero orders. These are fractions of incident power. [All 460 jobs](results/rayleigh_cpu/lumerical.csv).

The two largest mean meent gaps occur for [B05](#cutoff-b05) and [B02](#cutoff-b02). Both sweeps lie outside their original bands. For [C02](#cutoff-c02) the closing channels include both reflected and transmitted beams. [Chapter 4](#4-convergence-analysis) examines the sensitivity of these results to numerical settings.

![Case-level mean absolute gaps](results/rayleigh_cpu/overview.png)

**Reading the tables.** Power is the sum over the listed closing channels 0.001 nm below each cutoff. ΔR is the change in total reflectance from 0.001 nm below to 0.001 nm above. Both come from [Lumerical](results/rayleigh_cpu/lumerical.json). The shared mask sets evanescent power to zero. The s and p charts show total R and T just below the lowest listed cutoff.

### Cutoff B01

**Binary dielectric grating** · 24 points · 24 within the original band · [Far field](#far-b01) · [Case index](#1-computational-cases)

Mean absolute differences from Lumerical are 0.0671 pp for meent and 3.489e-11 pp for grcwa.

| Cutoff (nm) | Closing channels | Power s (%) | Power p (%) | ΔR s (pp) | ΔR p (pp) |
| --- | --- | --- | --- | --- | --- |
| 750 | T(-2,0), T(2,0) | 0.5227 | 0.05244 | 0.6724 | -0.001023 |
| 1000 | R(-1,0), R(1,0) | 0.0321 | 0.03041 | -0.03713 | -0.02509 |
| 1500 | T(-1,0), T(1,0) | 0.2462 | 0.1238 | 0.04071 | -0.01838 |

![B01 rayleigh s polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/B01_s.png)

![B01 rayleigh p polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/B01_p.png)

### Cutoff B02

**High-contrast grating** · 24 points · 0 within the original band · [Far field](#far-b02) · [Case index](#1-computational-cases)

Mean absolute differences from Lumerical are 0.9492 pp for meent and 3.289e-11 pp for grcwa.

| Cutoff (nm) | Closing channels | Power s (%) | Power p (%) | ΔR s (pp) | ΔR p (pp) |
| --- | --- | --- | --- | --- | --- |
| 525 | T(-2,0), T(2,0) | 0.3049 | 0.639 | 0.4675 | -0.02358 |
| 700 | R(-1,0), R(1,0) | 0.3295 | 0.08251 | -0.06365 | -0.07645 |
| 1050 | T(-1,0), T(1,0) | 0.03202 | 0.08026 | -0.01658 | 0.036 |

![B02 rayleigh s polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/B02_s.png)

![B02 rayleigh p polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/B02_p.png)

### Cutoff B03

**Conical incidence** · 48 points · 24 within the original band · [Far field](#far-b03) · [Case index](#1-computational-cases)

Mean absolute differences from Lumerical are 0.04802 pp for meent and 7.063e-11 pp for grcwa. Oblique incidence separates the positive and negative orders.

| Cutoff (nm) | Closing channels | Power s (%) | Power p (%) | ΔR s (pp) | ΔR p (pp) |
| --- | --- | --- | --- | --- | --- |
| 552.092292 | T(2,0) | 0.1262 | 0.1074 | 0.02265 | 0.03507 |
| 581.860956 | R(1,0) | 0.02227 | 0.05467 | -0.01765 | -0.06461 |
| 905.645682 | T(-2,0) | 0.02633 | 0.1247 | 0.005031 | -0.01401 |
| 1104.184583 | T(1,0) | 0.355 | 0.216 | 0.1194 | 0.04155 |
| 1288.967737 | R(-1,0) | 0.01399 | 0.02734 | -0.01093 | -0.02774 |
| 1811.291364 | T(-1,0) | 0.07921 | 0.16 | -0.005897 | -0.02244 |

![B03 rayleigh s polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/B03_s.png)

![B03 rayleigh p polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/B03_p.png)

### Cutoff B04

**Trapezoidal grating** · 24 points · 24 within the original band · [Far field](#far-b04) · [Case index](#1-computational-cases)

Mean absolute differences from Lumerical are 0.007287 pp for meent and 0.000835 pp for grcwa.

| Cutoff (nm) | Closing channels | Power s (%) | Power p (%) | ΔR s (pp) | ΔR p (pp) |
| --- | --- | --- | --- | --- | --- |
| 750 | T(-2,0), T(2,0) | 0.01847 | 0.0004619 | 0.002047 | -0.0001454 |
| 1000 | R(-1,0), R(1,0) | 0.05538 | 0.006326 | -0.05311 | -0.005483 |
| 1500 | T(-1,0), T(1,0) | 0.02845 | 0.02188 | 0.003622 | 0.00194 |

![B04 rayleigh s polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/B04_s.png)

![B04 rayleigh p polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/B04_p.png)

### Cutoff B05

**Wire-grid polarizer** · 24 points · 0 within the original band · [Far field](#far-b05) · [Case index](#1-computational-cases)

Mean absolute differences from Lumerical are 1.551 pp for meent and 2.229e-11 pp for grcwa. The metal permittivity is fixed far outside the design band.

| Cutoff (nm) | Closing channels | Power s (%) | Power p (%) | ΔR s (pp) | ΔR p (pp) |
| --- | --- | --- | --- | --- | --- |
| 150 | T(-2,0), T(2,0) | 0.01954 | 0.0671 | -0.0006843 | 0.01499 |
| 200 | R(-1,0), R(1,0) | 0.6448 | 1.083 | -0.09832 | -0.04876 |
| 300 | T(-1,0), T(1,0) | 0.005479 | 0.5995 | 0.00739 | 0.4855 |

![B05 rayleigh s polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/B05_s.png)

![B05 rayleigh p polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/B05_p.png)

### Cutoff B06

**Volume index grating** · 32 points · 0 within the original band · [Far field](#far-b06) · [Case index](#1-computational-cases)

Mean absolute differences from Lumerical are 5.134e-06 pp for meent and 1.115e-09 pp for grcwa. Both ports have the same exterior index.

| Cutoff (nm) | Closing channels | Power s (%) | Power p (%) | ΔR s (pp) | ΔR p (pp) |
| --- | --- | --- | --- | --- | --- |
| 594.066232 | R(2,0), T(2,0) | 0.02854 | 0.01003 | -0.01245 | -0.005248 |
| 905.933768 | R(-2,0), T(-2,0) | 0.0009914 | 4.519e-05 | 0.0002631 | -4.444e-05 |
| 1188.132464 | R(1,0), T(1,0) | 17.55 | 0.8373 | -9.648 | -0.4331 |
| 1811.867536 | R(-1,0), T(-1,0) | 1.466 | 0.05541 | -0.8654 | -0.0329 |

![B06 rayleigh s polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/B06_s.png)

![B06 rayleigh p polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/B06_p.png)

### Cutoff C01

**Perforated absorbing film** · 32 points · 0 within the original band · [Far field](#far-c01) · [Case index](#1-computational-cases)

Mean absolute differences from Lumerical are 0.02069 pp for meent and 6.492e-05 pp for grcwa.

| Cutoff (nm) | Closing channels | Power s (%) | Power p (%) | ΔR s (pp) | ΔR p (pp) |
| --- | --- | --- | --- | --- | --- |
| 282.842712 | R(-1,-1), R(-1,1), R(1,-1), R(1,1) | 0.004712 | 0.004712 | -0.0049 | -0.0049 |
| 400 | R(-1,0), R(0,-1), R(0,1), R(1,0) | 0.003255 | 0.003255 | -0.003265 | -0.003265 |
| 424.264069 | T(-1,-1), T(-1,1), T(1,-1), T(1,1) | 0.001271 | 0.001271 | -0.0001405 | -0.0001405 |
| 600 | T(-1,0), T(0,-1), T(0,1), T(1,0) | 0.001102 | 0.001102 | -0.0001992 | -0.0001992 |

![C01 rayleigh s polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/C01_s.png)

![C01 rayleigh p polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/C01_p.png)

### Cutoff C02

**Perforated dielectric slab** · 16 points · 0 within the original band · [Far field](#far-c02) · [Case index](#1-computational-cases)

Mean absolute differences from Lumerical are 0.071 pp for meent and 0.0007165 pp for grcwa. Each listed cutoff closes eight channels across both ports.

| Cutoff (nm) | Closing channels | Power s (%) | Power p (%) | ΔR s (pp) | ΔR p (pp) |
| --- | --- | --- | --- | --- | --- |
| 424.264069 | R(-1,-1), R(-1,1), R(1,-1), R(1,1), T(-1,-1), T(-1,1), T(1,-1), T(1,1) | 0.007133 | 0.007133 | -0.004312 | -0.004312 |
| 600 | R(-1,0), R(0,-1), R(0,1), R(1,0), T(-1,0), T(0,-1), T(0,1), T(1,0) | 0.008762 | 0.008762 | -0.006051 | -0.006051 |

![C02 rayleigh s polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/C02_s.png)

![C02 rayleigh p polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/C02_p.png)

### Cutoff C03

**Dielectric cylindrical meta-atom** · 32 points · 0 within the original band · [Far field](#far-c03) · [Case index](#1-computational-cases)

Mean absolute differences from Lumerical are 0.03351 pp for meent and 0.0001266 pp for grcwa.

| Cutoff (nm) | Closing channels | Power s (%) | Power p (%) | ΔR s (pp) | ΔR p (pp) |
| --- | --- | --- | --- | --- | --- |
| 212.132034 | R(-1,-1), R(-1,1), R(1,-1), R(1,1) | 0.01807 | 0.01807 | -0.02199 | -0.02199 |
| 300 | R(-1,0), R(0,-1), R(0,1), R(1,0) | 0.04201 | 0.04201 | -0.03072 | -0.03072 |
| 318.198052 | T(-1,-1), T(-1,1), T(1,-1), T(1,1) | 0.001102 | 0.001102 | 0.0002438 | 0.0002438 |
| 450 | T(-1,0), T(0,-1), T(0,1), T(1,0) | 0.0008867 | 0.0008867 | 0.0001797 | 0.0001797 |

![C03 rayleigh s polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/C03_s.png)

![C03 rayleigh p polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/C03_p.png)

### Cutoff C04

**Shallow rotated nanofin** · 32 points · 0 within the original band · [Far field](#far-c04) · [Case index](#1-computational-cases)

Mean absolute differences from Lumerical are 0.03745 pp for meent and 0.001068 pp for grcwa. The fin is rotated 45°.

| Cutoff (nm) | Closing channels | Power s (%) | Power p (%) | ΔR s (pp) | ΔR p (pp) |
| --- | --- | --- | --- | --- | --- |
| 282.842712 | R(-1,-1), R(-1,1), R(1,-1), R(1,1) | 0.01161 | 0.01161 | -0.01049 | -0.01049 |
| 400 | R(-1,0), R(0,-1), R(0,1), R(1,0) | 0.006269 | 0.006269 | -0.006738 | -0.006738 |
| 424.264069 | T(-1,-1), T(-1,1), T(1,-1), T(1,1) | 0.00113 | 0.00113 | 5.744e-05 | 5.744e-05 |
| 600 | T(-1,0), T(0,-1), T(0,1), T(1,0) | 0.0007606 | 0.0007606 | 2.275e-05 | 2.275e-05 |

![C04 rayleigh s polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/C04_s.png)

![C04 rayleigh p polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/C04_p.png)

### Cutoff C05

**Shifted dielectric bilayer** · 32 points · 0 within the original band · [Far field](#far-c05) · [Case index](#1-computational-cases)

Mean absolute differences from Lumerical are 0.02785 pp for meent and 0.0003609 pp for grcwa. The offset is 175 nm.

| Cutoff (nm) | Closing channels | Power s (%) | Power p (%) | ΔR s (pp) | ΔR p (pp) |
| --- | --- | --- | --- | --- | --- |
| 494.974747 | R(-1,-1), R(-1,1), R(1,-1), R(1,1) | 0.006831 | 0.006823 | -0.005416 | -0.005953 |
| 700 | R(-1,0), R(0,-1), R(0,1), R(1,0) | 0.005192 | 0.003236 | -0.004389 | -0.003388 |
| 742.46212 | T(-1,-1), T(-1,1), T(1,-1), T(1,1) | 0.0003853 | 0.0003831 | -2.717e-05 | -2.827e-05 |
| 1050 | T(-1,0), T(0,-1), T(0,1), T(1,0) | 0.0004788 | 0.0005048 | -1.505e-05 | -9.869e-06 |

![C05 rayleigh s polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/C05_s.png)

![C05 rayleigh p polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/C05_p.png)

### Cutoff C06

**First-order dielectric grating** · 32 points · 0 within the original band · [Far field](#far-c06) · [Case index](#1-computational-cases)

Mean absolute differences from Lumerical are 0.03488 pp for meent and 0.0003428 pp for grcwa.

| Cutoff (nm) | Closing channels | Power s (%) | Power p (%) | ΔR s (pp) | ΔR p (pp) |
| --- | --- | --- | --- | --- | --- |
| 353.553391 | R(-1,-1), R(-1,1), R(1,-1), R(1,1) | 0.008831 | 0.008831 | -0.007869 | -0.007869 |
| 500 | R(-1,0), R(0,-1), R(0,1), R(1,0) | 0.005403 | 0.005403 | -0.005729 | -0.005729 |
| 530.330086 | T(-1,-1), T(-1,1), T(1,-1), T(1,1) | 0.0008341 | 0.0008341 | 4.292e-05 | 4.292e-05 |
| 750 | T(-1,0), T(0,-1), T(0,1), T(1,0) | 0.0006361 | 0.0006361 | 2.276e-05 | 2.276e-05 |

![C06 rayleigh s polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/C06_s.png)

![C06 rayleigh p polarization, reflectance and transmittance](results/rayleigh_cpu/rayleigh/C06_p.png)

## 4 Convergence analysis

[1 Cases](#1-computational-cases) · [2 Far field](#2-far-field-results) · [3 Rayleigh anomalies](#3-rayleigh-observations) · [4 Convergence](#4-convergence-analysis)

### Acceptance criteria for the far field

Planar models use a Fresnel or multilayer reference with an absolute tolerance of 1e−8. Periodic models vary Fourier order, transverse grid and, where applicable, slice count independently. The usual refinement limits are 2.5e−4 in power and complex amplitude and 0.25° in phase. Cross-solver limits are 1e−3 and 0.5°. Both channel powers must reach 1e−4 for phase to count. Class C requires common eligibility across solvers. B02 and B05 use the indicated Li modes. [Detailed settings and retained native controls](TECHNICAL_APPENDIX.md#verification-method).

![Agreement relative to tolerances](results/figures/convergence-agreement.png)

### Five targeted Rayleigh checks

Each row follows one wavelength. Read the settings as half-order/grid/slices. The gap is the largest absolute difference from Lumerical across total R and T for s and p at each matching setting. These maxima differ from the sweep means in Chapter 3.

| Case | nm | Solver | Settings | Maximum gap (pp) |
| --- | --- | --- | --- | --- |
| B02 | 524.999 | meent | 16/512/1 → 32/512/1 → 48/512/1 | 5.1459 → 2.0571 → 1.2539 |
| B05 | 300.1 | meent | 16/512/1 → 32/512/1 → 48/512/1 | 7.349 → 2.7604 → 1.6434 |
| B04 | 750.001 | grcwa | 16/512/16 → 32/512/16 → 32/512/32 → 32/1024/32 | 0.0025427 → 0.0025409 → 0.00053365 → 0.00034436 |
| B06 | 1188.131464 | meent | 16/512/1 → 32/512/1 → 48/512/1 | 0.00016978 → 0.00016999 → 0.00017017 |
| C02 | 601 | meent | 3/512/1 → 5/512/1 → 7/512/1 | 0.14897 → 0.090038 → 0.064496 |

![Reflectance under two material operators](results/rayleigh_cpu/refinement.png)

**Material treatment.** In B02 and B05 the direct discrete Fourier control in meent stays within 3e−10 pp of Lumerical at the tested orders. The grcwa Li control follows native meent more closely. Lumerical also moves with order. Agreement at one truncation cannot establish a converged value.

**Geometry and order.** For B04, doubling the slices at fixed order 32 reduces the grcwa gap more than doubling order at 16 slices. C02 improves as both transverse orders increase. The B06 meent gap stays near 0.00017 pp, so further work should vary the grid independently.

**Reciprocity.** At 524 nm, a separate B02 measurement, the p-polarized reciprocal diffraction residual drops from 1.78e−4 to 1.20e−5 as half-order increases from 16 to 48. These selected checks leave the full sweep uncertified. [Refinement data](results/rayleigh_cpu/refinement.csv) · [Reproduction](results/rayleigh_cpu/README.md)

### Supporting evidence

The [technical appendix](TECHNICAL_APPENDIX.md) records per-solver errors, settings, software and the separate [near-field study](docs/nearfield.md). Local fields were investigated at six nominal configurations. Their results do not extend the far-field or cutoff point counts.

[1 Cases](#1-computational-cases) · [2 Far field](#2-far-field-results) · [3 Rayleigh anomalies](#3-rayleigh-observations) · [4 Convergence](#4-convergence-analysis)
