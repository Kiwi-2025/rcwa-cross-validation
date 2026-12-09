"""SPECTRA-RCWA 1.6.2 bridge to the benchmark's unit-power s/p channels.

GPU validation evidence is published for all 16 cases. Optional imports keep the other solvers usable
without installing PyTorch or SPECTRA-RCWA.
"""
from contextlib import nullcontext
from dataclasses import replace
from importlib.metadata import version
import os
from time import perf_counter

import numpy as np

from .base import Unavailable
from ..conventions import result_from_xy
from ..geometry import midpoint_phase, raster, rectangular_orders, shape_fourier_grid


def probe():
    try:
        import torch
        import spectra_rcwa
    except ImportError as exc:
        raise Unavailable("Install the spectra extra: pip install -e '.[spectra]'.") from exc
    device = torch.device(os.getenv("RCWA_SPECTRA_DEVICE", "cuda:0" if torch.cuda.is_available() else "cpu"))
    if device.type not in ("cpu", "cuda"):
        raise ValueError("RCWA_SPECTRA_DEVICE must specify cpu or a CUDA device.")
    if device.type == "cuda" and not torch.cuda.is_available():
        raise Unavailable("CUDA requested for SPECTRA-RCWA, but CUDA PyTorch is unavailable.")
    info = {"version": version("spectra-rcwa"), "torch": torch.__version__,
            "device": str(device), "precision": "complex128", "tf32": False,
            "boundary": "entire", "rayleigh_nudge": 0.0,
            "wavenumber": "full-precision 2*pi/lambda"}
    if device.type == "cuda":
        info.update(cuda=torch.version.cuda, gpu=torch.cuda.get_device_properties(device).name)
    return info


def solve(case, settings, *, li_factorization=False, exact_shapes=False):
    metadata = probe()
    import torch
    from spectra_rcwa import ColorRouterForward, Ray, SolverConfig, Stack
    from spectra_rcwa.geometry import TORCWA_PI

    if li_factorization and (case.dimensions != 1 or case.theta != 0
                            or len(case.layers) != 1 or not case.layers[0].shapes):
        raise ValueError("The Li adapter requires one patterned 1D layer at normal incidence.")
    if li_factorization and exact_shapes:
        raise ValueError("Li factorization and exact shape coefficients are separate numerical modes.")
    orders = rectangular_orders(case, settings)
    mx, my = map(int, orders.max(axis=0))
    shape = (settings.grid, settings.grid if case.dimensions == 2 else 1)
    if shape[0] < 4 * mx + 1 or shape[1] < 4 * my + 1:
        raise ValueError("SPECTRA-RCWA needs a grid of at least 4*half_order+1 along each axis.")
    device = torch.device(metadata["device"])
    # Use torch's complex128 algebra on Windows as well as Linux. The native
    # MAGMA preference and complex64 NVRTC kernels are unnecessary for this path.
    config = SolverConfig(factorization="li" if li_factorization else "laurent",
                          boundary="entire", cos_degree=8, cos_theta=1.0,
                          first_inverse="torch", boundary_inverse="torch",
                          layer_inverse="torch", step_inverse="torch", top_inverse="torch",
                          fused_kernels=False, handwritten_backward=False,
                          tf32_squaring_backward=False, linalg_library="")
    metadata["factorization"] = config.factorization
    if li_factorization:
        metadata["numerical_mode"] = "1D Li inverse rule"
    elif exact_shapes:
        metadata["numerical_mode"] = "Exact shape Fourier coefficients"

    class BenchmarkForward(ColorRouterForward):
        def geometry(self, indices, nudges):
            geometry = super().geometry(indices, nudges)
            # Upstream inherits torcwa's truncated pi. kx/ky do not depend on pi;
            # detector_z=0 and stack_field avoid detector synthesis phases.
            return replace(geometry, omega=geometry.omega * (np.pi / TORCWA_PI))

    materials = [abs(eps) for layer in case.layers for eps in
                 (layer.epsilon, *(s.epsilon for s in layer.shapes))]
    stack = Stack(period_um=tuple(p / 1000 for p in case.period), thickness_um=0,
                  density_shape=shape, fourier_orders=(mx, my),
                  eps_design=max(materials, default=1.0), eps_fill=1.0,
                  eps_in=case.incident, eps_out=case.exit,
                  detector_z_um=0, detector_samples=(2, 2), rayleigh_nudge=0.0,
                  truncation="rectangular")
    theta, phi = np.deg2rad([case.theta, case.phi])
    ray = Ray(theta, phi, 1.0, reference_index=float(np.sqrt(case.incident)))
    context = torch.cuda.device(device) if device.type == "cuda" else nullcontext()
    start = perf_counter()
    with context, torch.no_grad():
        previous_tf32 = torch.backends.cuda.matmul.allow_tf32
        try:
            torch.backends.cuda.matmul.allow_tf32 = False
            if device.type == "cuda":
                torch.cuda.synchronize(device)
                torch.cuda.reset_peak_memory_stats(device)
                start = perf_counter()
            forward = BenchmarkForward(stack=stack, rays=[ray], wavelengths_nm=[case.wavelength],
                                       device=device, dtype=torch.complex128, config=config)
            layers = []
            for layer in case.layers:
                thickness = layer.thickness / 1000
                if not layer.shapes:
                    layers.append(forward.uniform_block(layer.epsilon, thickness))
                    continue
                pixels = (shape_fourier_grid(layer, case, settings.grid, max(mx, my)) if exact_shapes
                          else raster(layer, case, settings.grid, midpoint=True))
                # The pinned 1.6.2 helper accepts epsilon maps as complex densities
                # with fill=0 and design=1. This preserves all materials, including
                # the many index values used to represent the B06 sinusoid.
                maps = torch.as_tensor(pixels, dtype=torch.complex128, device=device)[None]
                zero = torch.zeros(1, dtype=torch.complex128, device=device)
                matrices = forward._econv_of(maps, zero, torch.ones_like(zero))
                layers.append((matrices, thickness))
            if not layers:
                layers.append(forward.uniform_block(case.incident, 0.0))
            below, top = forward.stack_field(layers, return_top=True)
            incident = forward.geometry([0], [0.0]).e_in
            fields = torch.stack((top - incident, below))[:, 0].cpu().numpy()
            fields = fields.reshape(2, 2, len(orders), 2).transpose(0, 2, 1, 3)
            # Native inputs are p*cos(phi)-s*sin(phi), p*sin(phi)+s*cos(phi).
            fields = fields @ np.array([[-np.sin(phi), np.cos(phi)],
                                        [np.cos(phi), np.sin(phi)]])
            if device.type == "cuda":
                torch.cuda.synchronize(device)
                metadata["peak_allocated_bytes"] = torch.cuda.max_memory_allocated(device)
            metadata["compute_seconds"] = perf_counter() - start
        finally:
            torch.backends.cuda.matmul.allow_tf32 = previous_tf32
    fields *= midpoint_phase(orders, settings.grid)[None, :, None, None]
    return result_from_xy(case, orders, fields, metadata)
