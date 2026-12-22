# Planar stacks

[All cases](../README.md) · [Report](../../BENCHMARK_REPORT.md) · [Run a case](../../docs/reproduction.md#explore-or-reproduce-a-single-case)

## A01 · Fresnel interface

Compare both incidence directions against Fresnel coefficients, including Brewster reflection and total internal reflection.

[Notebook](A01/A01.ipynb) · [Parameters](A01/case.yaml) · [FDTD project](A01/model.fsp) · [LSF](A01/model.lsf) · [Geometry](../../results/figures/A01/geometry.png)

[Far-field results](../../BENCHMARK_REPORT.md#far-a01) · [s chart](../../results/rayleigh_cpu/published/A01_s.png) · [p chart](../../results/rayleigh_cpu/published/A01_p.png)

![A01 first far-field point, s polarization](../../results/rayleigh_cpu/published/A01_s.png)

## A02 · Antireflection film

Check the reflection minimum and complex transmission against an independent thin-film calculation.

[Notebook](A02/A02.ipynb) · [Parameters](A02/case.yaml) · [FDTD project](A02/model.fsp) · [LSF](A02/model.lsf) · [Geometry](../../results/figures/A02/geometry.png)

[Far-field results](../../BENCHMARK_REPORT.md#far-a02) · [s chart](../../results/rayleigh_cpu/published/A02_s.png) · [p chart](../../results/rayleigh_cpu/published/A02_p.png)

![A02 first far-field point, s polarization](../../results/rayleigh_cpu/published/A02_s.png)

## A03 · DBR mirror

Check layer order, stopband and phase for eight quarter-wave dielectric pairs at a design wavelength of 1550 nm.

[Notebook](A03/A03.ipynb) · [Parameters](A03/case.yaml) · [FDTD project](A03/model.fsp) · [LSF](A03/model.lsf) · [Geometry](../../results/figures/A03/geometry.png)

[Far-field results](../../BENCHMARK_REPORT.md#far-a03) · [s chart](../../results/rayleigh_cpu/published/A03_s.png) · [p chart](../../results/rayleigh_cpu/published/A03_p.png)

![A03 first far-field point, s polarization](../../results/rayleigh_cpu/published/A03_s.png)

## A04 · Absorbing metal film

Check passive absorption and phase against the thin-film reference. The metal uses a fixed illustrative near-infrared permittivity.

[Notebook](A04/A04.ipynb) · [Parameters](A04/case.yaml) · [FDTD project](A04/model.fsp) · [LSF](A04/model.lsf) · [Geometry](../../results/figures/A04/geometry.png)

[Far-field results](../../BENCHMARK_REPORT.md#far-a04) · [s chart](../../results/rayleigh_cpu/published/A04_s.png) · [p chart](../../results/rayleigh_cpu/published/A04_p.png)

![A04 first far-field point, s polarization](../../results/rayleigh_cpu/published/A04_s.png)
