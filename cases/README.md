# Model catalog

[Chapter 1](../BENCHMARK_REPORT.md#1-computational-cases) lists the scan bounds and physical question for each model. Choose a family to open a notebook, inspect the geometry or jump to its charts.

| Family | Cases | Physical controls |
| --- | --- | --- |
| [A · Planar stacks](A/README.md) | A01–A04 | Interface, coating, mirror and absorbing film. Only the zero order is present. |
| [B · Gratings](B/README.md) | B01–B06 | Index contrast, incidence angle, profile, absorption and volume modulation. |
| [C · Arrays](C/README.md) | C01–C06 | Holes, pillars, rotation, displacement and diffraction in two transverse directions. |

The YAML files define the geometry and scans. The notebook provides the mathematical model and solver settings. Each Lumerical project opens at the first excitation. Run an LSF reconstruction only in an empty document because it clears the layout.

[Run a case](../docs/reproduction.md#explore-or-reproduce-a-single-case) · [Chart archive](../results/rayleigh_cpu/all_points.zip)
