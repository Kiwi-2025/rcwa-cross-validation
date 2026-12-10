"""1D Li inverse-rule solve and continuous-Dx normal-field reconstruction.

See Weismann et al., arXiv:1507.06364, equation (4). Horizontal-interface
residuals refer to the native Fourier solution, not corrected point traces.
"""
from dataclasses import asdict

import numpy as np
from numpy.polynomial.legendre import leggauss

from ..conventions import incident_basis
from ..geometry import raster
from ..solvers.grcwa_cpu import _li_layer
from .nearfield import build, cache_amplitudes, field_fourier, flux, synthesis, loss_quadrature_matrix


def evaluate_li(case, settings, *, field_grid=4096, z_nodes=128, probe_grid=24, **unused):
    if case.dimensions != 1 or len(case.layers) != 1 or case.theta != 0:
        raise ValueError("Li reconstruction requires one patterned 1D layer at normal incidence.")
    from grcwa.fft_funs import get_conv

    layer = case.layers[0]
    pixels = raster(layer, case, settings.grid, midpoint=True)
    sim = build(case, settings)
    _li_layer(sim, pixels)
    normal = np.linalg.inv(get_conv(1/pixels.size, 1/pixels, sim.G))
    loss_matrix = loss_quadrature_matrix(sim, case, settings, layer, field_grid)
    # Construct the midpoint quadrature of Im(eps)/|eps|^2 independently.
    eps = raster(layer, case, field_grid, midpoint=True)
    weight = eps.imag/abs(eps)**2
    spectrum = np.fft.fft2(weight)/weight.size
    diff = sim.G[:, None, :] - sim.G[None, :, :]
    phase = np.pi*(diff.sum(axis=-1)/settings.grid-diff[..., 0]/field_grid)
    normal_loss = spectrum[diff[..., 0] % field_grid, diff[..., 1] % 1]*np.exp(1j*phase)
    probe_phase, probe_shape = synthesis(sim, case, settings, probe_grid)
    probe_eps = raster(layer, case, probe_grid, midpoint=True).ravel()
    source, kzi = incident_basis(case)
    k = np.array([0, 0, np.sqrt(case.incident)])
    zero = np.flatnonzero(np.all(sim.G == 0, axis=1))[0]
    nodes, weights = leggauss(z_nodes)
    rows, probes = [], []
    for pol in range(2):
        sim.a0 = np.zeros(2*sim.nG, complex)
        sim.a0[[zero, zero+sim.nG]] = np.cross(k, source[:, pol])[:2]
        sim.bN = np.zeros_like(sim.a0)
        sim.direction = "forward"
        cache_amplitudes(sim)
        r, t = (float(np.real(v))/kzi for v in sim.RT_Solve(normalize=0))
        integral, raw_integral = 0.0, 0.0
        for node, w in zip(nodes, weights, strict=True):
            f = field_fourier(sim, 1, (node+1)*layer.thickness/2)
            dx = normal@f[0, 0]
            density = np.vdot(dx, normal_loss@dx).real
            density += np.einsum("cn,nm,cm->", f[0, 1:].conj(), loss_matrix, f[0, 1:]).real
            raw_density = np.einsum("cn,nm,cm->", f[0].conj(), loss_matrix, f[0]).real
            integral += w*density*layer.thickness/2
            raw_integral += w*raw_density*layer.thickness/2
        factor = 2*np.pi/case.wavelength/kzi
        volume, raw_volume = factor*integral, factor*raw_integral
        top, bottom = field_fourier(sim, 1, 0), field_fourier(sim, 1, layer.thickness)
        flux_absorption = (flux(top)-flux(bottom))/kzi
        samples = []
        for fraction in (.25, .5, .75):
            f = field_fourier(sim, 1, layer.thickness*fraction)
            sample = np.einsum("pn,acn->pac", probe_phase, f)
            sample[:, 0, 0] = (probe_phase@(normal@f[0, 0]))/probe_eps
            samples.append(sample)
        probes.append(samples)
        jumps = []
        for i in (0, 1):
            left = field_fourier(sim, i, 0 if i == 0 else layer.thickness)[:, :2]
            right = field_fourier(sim, i+1, 0)[:, :2]
            jumps.append({"interface": i, **{name: float(np.linalg.norm(left[a]-right[a])/max(np.linalg.norm(left[a]), np.linalg.norm(right[a]), 1e-30))
                          for a, name in enumerate(("relative_Et_jump", "relative_Ht_jump"))}})
        rows.append({"polarization": "sp"[pol], "R": r, "T": t, "far_absorption": 1-r-t,
                     "volume_absorption": float(volume), "absorption_error": abs(float(volume)-(1-r-t)),
                     "raw_li_volume_absorption": float(raw_volume), "raw_li_absorption_error": abs(float(raw_volume)-(1-r-t)),
                     "layers": [{"layer": 0, "volume_absorption": float(volume), "flux_absorption": flux_absorption,
                                 "volume_flux_error": abs(float(volume)-flux_absorption)}], "interfaces": jumps})
    eps_probe = probe_eps.reshape(probe_shape)
    mask = (eps_probe != np.roll(eps_probe, 1, 0)) | (eps_probe != np.roll(eps_probe, -1, 0))
    return {"settings": asdict(settings), "field_grid": field_grid, "z_nodes": z_nodes,
            "probe_grid": probe_grid, "probe_shape": list(probe_shape), "polarizations": rows,
            "numerical_mode": "1D Li inverse rule with continuous-Dx reconstruction",
            "boundary_scope": "native Fourier horizontal interface algebra"}, np.asarray(probes), np.tile(mask.ravel(), (3, 1))
