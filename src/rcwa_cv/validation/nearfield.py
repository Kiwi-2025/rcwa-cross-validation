"""Independent real-space absorption quadrature and near-field convergence study.

Run with python -m rcwa_cv.validation.nearfield. Does not alter benchmark.json.
H is stored in impedance-normalized units Z0*H; lengths are in nm.
"""
from argparse import ArgumentParser
from dataclasses import asdict, replace
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path
import platform
from time import perf_counter

import numpy as np
from numpy.polynomial.legendre import leggauss
from threadpoolctl import threadpool_limits

from ..case_loader import ROOT, catalog, load_case, resolve
from ..conventions import incident_basis
from ..geometry import raster, rectangular_orders
from ..models import SolverSettings
from ..solvers.grcwa_cpu import _set_rectangular_basis
from ..storage import write_json


def build(case, settings):
    import grcwa

    grcwa.set_backend("numpy")
    orders = rectangular_orders(case, settings)
    lx, ly = case.period
    if case.dimensions < 2:
        ly = min(ly, lx / (4 * max(1, settings.order) + 4))
    sim = grcwa.obj(len(orders) + (case.dimensions < 2), [lx, 0], [0, ly],
                    1 / case.wavelength, *np.deg2rad([case.theta, case.phi]), verbose=0)
    sim.Add_LayerUniform(0, case.incident)
    maps = []
    for layer in case.layers:
        if layer.shapes:
            eps = raster(layer, case, settings.grid, midpoint=True)
            sim.Add_LayerGrid(layer.thickness, *eps.shape)
            maps.append(eps.ravel())
        else:
            sim.Add_LayerUniform(layer.thickness, layer.epsilon)
    sim.Add_LayerUniform(0, case.exit)
    sim.Init_Setup(Gmethod=int(case.dimensions == 2))
    # Explicitly retain the same rectangular harmonics at every refinement.
    _set_rectangular_basis(sim, orders)
    if maps:
        sim.GridLayer_geteps(np.concatenate(maps))
    return sim


def field_fourier(sim, layer, z):
    e, h = sim.Solve_FieldFourier(layer, z)
    result = np.stack((e, h))  # (E/H, component, order)
    if not np.isfinite(result).all():
        raise ValueError("Non-finite near field; check diffraction cutoffs.")
    return result


def cache_amplitudes(sim):
    """Reuse native modal amplitudes at all depths of one fixed excitation."""
    from grcwa.rcwa import SolveExterior, SolveInterior, TranslateAmplitudes

    cache = {}

    def at(layer, z):
        if layer not in cache:
            if layer in (0, sim.Layer_N-1):
                an, b0 = SolveExterior(sim.a0, sim.bN, sim.q_list, sim.phi_list, sim.kp_list, sim.thickness_list)
                cache[layer] = (sim.a0, b0) if layer == 0 else (an, sim.bN)
            else:
                cache[layer] = SolveInterior(layer, sim.a0, sim.bN, sim.q_list, sim.phi_list, sim.kp_list, sim.thickness_list)
        return TranslateAmplitudes(sim.q_list[layer], sim.thickness_list[layer], z, *cache[layer])

    sim.GetAmplitudes = at


def flux(f):
    """Twice the cell-average physical Sz, in units epsilon0*c."""
    return float(np.real(np.sum(f[0, 0] * f[1, 1].conj() - f[0, 1] * f[1, 0].conj())))


def synthesis(sim, case, settings, count):
    nx, ny = count, count if case.dimensions == 2 else 1
    x = (np.arange(nx) + .5) * case.period[0] / nx
    y = (np.arange(ny) + .5) * case.period[1] / ny
    xx, yy = np.meshgrid(x, y, indexing="ij")
    # Correct the midpoint-sampled material FFT origin. Bloch phase is retained.
    correction = np.pi * sim.G.sum(axis=1) / settings.grid
    phase = np.exp(1j * (xx.ravel()[:, None] * sim.kx + yy.ravel()[:, None] * sim.ky - correction))
    return phase, (nx, ny)


def loss_quadrature_matrix(sim, case, settings, layer, count):
    """FFT evaluation of the same real-space midpoint loss quadrature.

    This integrates the sampled local loss, not the solver's material matrix.
    It is exactly equivalent to summing loss*|E|^2 at the midpoint nodes.
    """
    loss = raster(layer, case, count, midpoint=True).imag
    spectrum = np.fft.fft2(loss)/loss.size
    difference = sim.G[:, None, :] - sim.G[None, :, :]
    nx, ny = loss.shape
    values = spectrum[difference[..., 0] % nx, difference[..., 1] % ny]
    phase = np.pi*(difference.sum(axis=-1)/settings.grid
                   - difference[..., 0]/nx - difference[..., 1]/ny)
    return values*np.exp(1j*phase)


def evaluate(case, settings, *, field_grid=64, z_nodes=12, probe_grid=24, absorption_method="spatial"):
    """Both incident polarizations, independently integrated Im(eps)*|E|^2.

    E is reconstructed directly from the native Fourier series, without the
    improved boundary reconstruction of Weismann et al. (2015).
    """
    sim = build(case, settings)
    source, kzi = incident_basis(case)
    theta, phi = np.deg2rad([case.theta, case.phi])
    k = np.sqrt(case.incident) * np.array([np.sin(theta)*np.cos(phi), np.sin(theta)*np.sin(phi), np.cos(theta)])
    zero = np.flatnonzero(np.all(sim.G == 0, axis=1))[0]
    if absorption_method not in ("spatial", "fft_quadrature"):
        raise ValueError("Unknown absorption quadrature method.")
    phase = synthesis(sim, case, settings, field_grid)[0] if absorption_method == "spatial" else None
    loss_matrices = [loss_quadrature_matrix(sim, case, settings, layer, field_grid)
                     for layer in case.layers] if absorption_method == "fft_quadrature" else None
    probe_phase, probe_shape = synthesis(sim, case, settings, probe_grid)
    nodes, weights = leggauss(z_nodes)
    probes, rows = [], []
    boundary_masks = []
    for layer in case.layers:
        eps = raster(layer, case, probe_grid, midpoint=True)
        edge = np.zeros(eps.shape, bool)
        for axis in range(2 if case.dimensions == 2 else 1):
            edge |= eps != np.roll(eps, 1, axis=axis)
            edge |= eps != np.roll(eps, -1, axis=axis)
        boundary_masks.extend([edge.ravel()] * 3)
    for pol in range(2):
        magnetic = np.cross(k, source[:, pol])
        sim.a0 = np.zeros(2 * sim.nG, complex)
        sim.a0[[zero, zero + sim.nG]] = magnetic[:2]
        sim.bN = np.zeros_like(sim.a0)
        sim.direction = "forward"
        cache_amplitudes(sim)
        r, t = (float(np.real(v)) / kzi for v in sim.RT_Solve(normalize=0))
        layers, pol_probes = [], []
        for li, layer in enumerate(case.layers, 1):
            eps_loss = raster(layer, case, field_grid, midpoint=True).imag.ravel()
            integral = 0.0
            for node, weight in zip(nodes, weights, strict=True):
                z = (node + 1) * layer.thickness / 2
                f = field_fourier(sim, li, z)
                if phase is not None:
                    electric = phase @ f[0].T
                    density = np.mean(eps_loss * np.sum(abs(electric)**2, axis=1))
                else:
                    density = np.einsum("cn,nm,cm->", f[0].conj(), loss_matrices[li-1], f[0]).real
                integral += weight * density * layer.thickness / 2
            volume = 2*np.pi / case.wavelength / kzi * integral
            top, bottom = field_fourier(sim, li, 0), field_fourier(sim, li, layer.thickness)
            flux_loss = (flux(top) - flux(bottom)) / kzi
            layers.append({"layer": li-1, "volume_absorption": float(volume), "flux_absorption": flux_loss,
                           "volume_flux_error": abs(float(volume) - flux_loss)})
            for fraction in (.25, .5, .75):
                f = field_fourier(sim, li, fraction * layer.thickness)
                pol_probes.append(np.einsum("pn,acn->pac", probe_phase, f))
        jumps = []
        for li in range(len(case.layers) + 1):
            left_z = 0 if li == 0 else case.layers[li-1].thickness
            left = field_fourier(sim, li, left_z)[:, :2]
            right = field_fourier(sim, li+1, 0)[:, :2]
            jumps.append({"interface": li, **{
                name: float(np.linalg.norm(left[a]-right[a]) / max(np.linalg.norm(left[a]), np.linalg.norm(right[a]), 1e-30))
                for a, name in enumerate(("relative_Et_jump", "relative_Ht_jump"))}})
        total = sum(v["volume_absorption"] for v in layers)
        rows.append({"polarization": "sp"[pol], "R": r, "T": t, "far_absorption": 1-r-t,
                     "volume_absorption": total, "absorption_error": abs(total-(1-r-t)),
                     "layers": layers, "interfaces": jumps})
        probes.append(np.asarray(pol_probes))
    return {"settings": asdict(settings), "field_grid": field_grid, "z_nodes": z_nodes,
            "absorption_method": absorption_method,
            "probe_grid": probe_grid, "probe_shape": list(probe_shape), "polarizations": rows}, np.asarray(probes), np.asarray(boundary_masks)


def field_changes(coarse, fine, mask):
    result = {}
    # arrays: polarization, layer/height, point, E/H, component
    for a, name in enumerate(("E", "H")):
        for region, selected in (("all", np.ones_like(mask, bool)), ("bulk", ~mask), ("boundary_band", mask)):
            if not selected.any():
                result[f"relative_{name}_{region}"] = None
                continue
            left, right = coarse[..., a, :][:, selected], fine[..., a, :][:, selected]
            result[f"relative_{name}_{region}"] = float(np.linalg.norm(left-right) / max(np.linalg.norm(right), 1e-30))
    return result


def planar_reference(case, probe_grid=24):
    """Independent scalar interface system, not grcwa's field reconstruction."""
    if case.dimensions:
        raise ValueError("Planar reference requires homogeneous layers.")
    eps = np.array([case.incident, *(l.epsilon for l in case.layers), case.exit], complex)
    thickness = np.array([0, *(l.thickness for l in case.layers), 0])
    theta, phi = np.deg2rad([case.theta, case.phi])
    kt = np.sqrt(case.incident)*np.sin(theta)
    q = np.sqrt(eps-kt**2+0j)
    q = np.where(q.imag < 0, -q, q)
    k0 = 2*np.pi/case.wavelength
    phase = np.exp(1j*k0*q*thickness)
    tangent = np.array([np.cos(phi), np.sin(phi), 0])
    s = np.array([-np.sin(phi), np.cos(phi), 0])
    zhat = np.array([0, 0, 1])
    x = (np.arange(probe_grid)+.5)*case.period[0]/probe_grid
    lateral = np.exp(1j*k0*kt*(x*np.cos(phi)+case.period[1]/2*np.sin(phi)))
    probes = []
    n = len(eps)
    for pol, y in enumerate((q, eps/q)):
        matrix = np.zeros((2*n, 2*n), complex)
        rhs = np.zeros(2*n, complex)
        matrix[0, 0], rhs[0] = 1, 1 if pol == 0 else np.cos(theta)
        matrix[1, -1] = 1
        for j in range(n-1):
            a, b = 2+2*j, 3+2*j
            matrix[a, 2*j:2*j+4] = [phase[j], 1, -1, -phase[j+1]]
            matrix[b, 2*j:2*j+4] = [y[j]*phase[j], -y[j], -y[j+1], y[j+1]*phase[j+1]]
        amplitudes = np.linalg.solve(matrix, rhs).reshape(n, 2)
        rows = []
        for j in range(1, n-1):
            for fraction in (.25, .5, .75):
                z = fraction*thickness[j]
                a = amplitudes[j, 0]*np.exp(1j*k0*q[j]*z)
                b = amplitudes[j, 1]*np.exp(1j*k0*q[j]*(thickness[j]-z))
                if pol == 0:
                    e, h = s*(a+b), -q[j]*tangent*(a-b)+kt*zhat*(a+b)
                else:
                    e, h = tangent*(a+b)-kt/q[j]*zhat*(a-b), s*eps[j]/q[j]*(a-b)
                rows.append(lateral[:, None, None]*np.stack((e, h))[None])
        probes.append(rows)
    return np.asarray(probes)


def run(selected, output):
    output.mkdir(parents=True, exist_ok=True)
    report = {"scope": "grcwa native Laurent near-field study; nominal points only", "host": platform.platform(),
              "created_utc": datetime.now(timezone.utc).isoformat(),
              "source_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
              "software": {n: version(n) for n in ("grcwa", "numpy", "scipy", "rcwa-cross-validation")},
              "thresholds": {"absorption_absolute": 1e-3, "tangential_relative": 1e-7, "field_relative": 1e-2},
              "cases": []}
    for name in selected:
        spec = load_case(catalog(name)[0])
        dim = spec["periodic_dimensions"]
        orders = (0,) if dim == 0 else (2, 3, 4) if dim == 2 else (4, 8, 12)
        base = SolverSettings(orders[-1], 256, 16 if name == "B04" else 1)
        configs = [("order", replace(base, order=o), 128, 24) for o in orders]
        configs += [("material_grid", replace(base, grid=128), 128, 24),
                    ("xy_quadrature", base, 64, 24), ("z_quadrature", base, 128, 12)]
        entries, arrays = [], []
        for axis, settings, xy, nz in configs:
            case = resolve(spec, "nominal", {}, settings)
            start = perf_counter()
            entry, probes, mask = evaluate(case, settings, field_grid=xy, z_nodes=nz)
            entry.update(axis=axis, seconds=perf_counter()-start)
            entries.append(entry)
            arrays.append(probes)
            print(name, axis, settings.order, max(p["absorption_error"] for p in entry["polarizations"]), flush=True)
        final = len(orders)-1
        for i, entry in enumerate(entries):
            entry["change_to_final"] = field_changes(arrays[i], arrays[final], mask)
            entry["absorption_change_to_final"] = max(abs(a["volume_absorption"]-b["volume_absorption"])
                for a, b in zip(entry["polarizations"], entries[final]["polarizations"], strict=True))
        field_deltas = [field_changes(arrays[i], arrays[i+1], mask) for i in range(len(orders)-1)]
        near_converged = all(max(d["relative_E_all"], d["relative_H_all"]) <= 1e-2 for d in field_deltas) if field_deltas else True
        final_rows = entries[final]["polarizations"]
        analytic = None
        if dim == 0:
            analytic = field_changes(planar_reference(resolve(spec, "nominal", {}, base)), arrays[final], mask)
        absorption_pass = all(p["absorption_error"] <= 1e-3 for p in final_rows)
        boundary_pass = all(max(j["relative_Et_jump"], j["relative_Ht_jump"]) <= 1e-7 for p in final_rows for j in p["interfaces"])
        quadrature_pass = all(e["absorption_change_to_final"] <= 2.5e-4 for e in entries[len(orders):])
        mesh_field_pass = max(entries[len(orders)]["change_to_final"]["relative_E_all"],
                              entries[len(orders)]["change_to_final"]["relative_H_all"]) <= 1e-2
        layer_pass = all(l["volume_flux_error"] <= 1e-3 for p in final_rows for l in p["layers"])
        analytic_pass = analytic is None or max(analytic["relative_E_all"], analytic["relative_H_all"]) <= 1e-8
        record = {"case": name, "definition": spec, "status": "PASS" if absorption_pass and boundary_pass and near_converged and quadrature_pass and analytic_pass and mesh_field_pass and layer_pass else "UNVERIFIED",
                  "planar_reference_field_errors": analytic,
                  "per_layer_balance_pass": layer_pass, "nearfield_mesh_converged": mesh_field_pass,
                  "absorption_pass": absorption_pass, "horizontal_boundary_pass": boundary_pass,
                  "nearfield_order_converged": near_converged, "quadrature_and_mesh_converged": quadrature_pass,
                  "order_field_changes": field_deltas, "final_entry": final, "entries": entries}
        report["cases"].append(record)
        np.savez_compressed(output/f"{name}-fields.npz", fields=np.asarray(arrays), boundary_band=mask)
        write_json(output/"study.json", report)
    render(report, output)
    return report


def render(report, output):
    """Publish only measured results, keeping unresolved refinements visible."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    lines = ["# Near-field and independent absorption pilot", "",
             f"Measured on {report['host']}. Scope: {report['scope']}.", "",
             "Only nominal excitation points are studied. This is separate from the far-field benchmark; "
             "passing far-field results do not certify these near fields. The companion "
             "[torcwa GPU comparison](CROSS_FRAMEWORK.md) checks agreement of internal E/H "
             "at matching physical probes and numerical settings.", "",
             "| Case | Max volume vs 1-R-T error | Max layer volume vs flux error | Max tangential jump | "
             "Order E/H converged | Material mesh E/H converged | Integration and mesh absorption converged | Status |",
             "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    for rec in report["cases"]:
        final = rec["entries"][rec["final_entry"]]
        rows = final["polarizations"]
        error = max(p["absorption_error"] for p in rows)
        layer_error = max(l["volume_flux_error"] for p in rows for l in p["layers"])
        jump = max(max(j["relative_Et_jump"], j["relative_Ht_jump"]) for p in rows for j in p["interfaces"])
        lines.append(f"| {rec['case']} | {error:.3g} | {layer_error:.3g} | {jump:.3g} | "
                     f"{rec['nearfield_order_converged']} | {rec['nearfield_mesh_converged']} | "
                     f"{rec['quadrature_and_mesh_converged']} | {rec['status']} |")
        order_rows = [e for e in rec["entries"] if e["axis"] == "order"]
        if len(order_rows) > 1:
            axes[0].plot([e["settings"]["order"] for e in order_rows],
                         [max(max(p["absorption_error"] for p in e["polarizations"]), 1e-16) for e in order_rows], "o-", label=rec["case"])
            axes[1].plot([e["settings"]["order"] for e in order_rows[1:]],
                         [max(d["relative_E_all"], d["relative_H_all"], 1e-16) for d in rec["order_field_changes"]], "o-", label=rec["case"])
    axes[0].set(xlabel="Fourier half-order", ylabel="Absolute absorption mismatch", yscale="log")
    axes[1].set(xlabel="Fine Fourier half-order", ylabel="Relative change of internal E/H", yscale="log")
    for ax, threshold in zip(axes, (1e-3, 1e-2)):
        ax.axhline(threshold, color="gray", ls="--", label="Pilot threshold")
        ax.legend(fontsize=8)
    fig.savefig(output/"convergence.png", dpi=160)
    plt.close(fig)
    lines += ["", "![Absorption balance and near-field order refinement](convergence.png)", "",
              "`study.json` contains both s/p inputs, per-layer volume and flux absorption, every horizontal "
              "interface residual, and separate order/material-grid/transverse-quadrature/depth-quadrature refinements. "
              "`*-fields.npz` stores complex E/H at fixed physical probes for every configuration; "
              "the axes are configuration, input s/p, layer/height, point, E/H, Cartesian component. "
              "The z samples in each layer are 1/4, 1/2 and 3/4 of its thickness. "
              "`boundary_band` marks probe cells adjacent to a material change on the fixed probe grid.", "",
              "UNVERIFIED means at least one stated convergence or balance criterion failed. Thresholds were "
              "not relaxed. A small tangential residual checks the solved horizontal-interface algebra; "
              "it does not establish accuracy at lateral material edges. Lossless cases provide field and "
              "boundary controls; their zero loss integral alone is not an absorption accuracy check.", "",
              "See [method, normalization and limitations](../../docs/nearfield.md)."]
    (output/"README.md").write_text("\n".join(lines)+"\n", encoding="utf-8")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--cases", nargs="+", default=["A02", "A04", "B01", "B05", "C01", "C05"])
    parser.add_argument("--output", type=Path, default=ROOT/"results/nearfield")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        run(args.cases, args.output)


if __name__ == "__main__":
    main()
