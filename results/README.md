# Results and data files

[Main report](../BENCHMARK_REPORT.md) · [Cases](../cases/README.md) · [Reproduction](../docs/reproduction.md)

| Study | What the files contain |
| --- | --- |
| [Far field](../BENCHMARK_REPORT.md#2-far-field-results) | [Benchmark JSON](benchmark.json) contains the 80 excitation points, solver modes, R/T by order, complex amplitudes and refinement records. [Validation JSON](benchmark_validation.json) records the benchmark checks. |
| [Rayleigh observations](../BENCHMARK_REPORT.md#3-rayleigh-observations) | [CPU data guide](rayleigh_cpu/README.md) covers 352 forward points and 108 Lumerical reverse jobs. The sweep uses separate settings and has its own coverage. |
| [Convergence](../BENCHMARK_REPORT.md#4-convergence-analysis) | [Per-solver settings](../TECHNICAL_APPENDIX.md#case-overview) and [targeted checks](rayleigh_cpu/refinement.csv) document different levels of evidence. |
| [Charts](rayleigh_cpu/all_points.zip) | 160 published and 704 cutoff PNGs. Download the [viewer](rayleigh_cpu/index.html) to inspect the same points offline. |

## Supporting near-field evidence

Six nominal configurations have separate local-field, absorption and interface tests. The [pilot](nearfield/README.md), [framework comparison](nearfield/CROSS_FRAMEWORK.md) and [higher-order study](nearfield/followup/README.md) retain the native B05 control and the Li/continuous-Dx reconstruction. The native B05 result remains unverified. The [method](../docs/nearfield.md) explains why these checks have their own scope.
