"""Compare native torcwa GPU internal E/H against saved grcwa probe fields."""
from argparse import ArgumentParser
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
import os
import platform

import numpy as np
from threadpoolctl import threadpool_limits

from ..case_loader import ROOT, resolve
from ..conventions import incident_basis
from ..geometry import raster, rectangular_orders
from ..models import SolverSettings
from ..storage import read_json, write_json
from .nearfield import field_changes


def fields(case, settings, probe_grid=24):
    import torch
    import torcwa

    device = torch.device(os.getenv("RCWA_CUDA_DEVICE", "cuda:0"))
    if device.type != "cuda" or not torch.cuda.is_available():
        raise RuntimeError("The torcwa cross-framework study requires CUDA.")
    order = rectangular_orders(case, settings).max(axis=0).tolist()
    previous_tf32 = torch.backends.cuda.matmul.allow_tf32
    try:
        torch.backends.cuda.matmul.allow_tf32 = False
        with torch.cuda.device(device), torch.no_grad():
            sim = torcwa.rcwa(1/case.wavelength, order, case.period, dtype=torch.complex128, device=device)
            sim.omega = 2*np.pi/case.wavelength
            sim.add_input_layer(eps=case.incident)
            sim.add_output_layer(eps=case.exit)
            sim.set_incident_angle(*np.deg2rad([case.theta, case.phi]))
            for layer in case.layers:
                eps = torch.as_tensor(raster(layer, case, settings.grid, midpoint=True), dtype=torch.complex128, device=device) if layer.shapes else layer.epsilon
                sim.add_layer(layer.thickness, eps=eps)
            sim.solve_global_smatrix()
            source, _ = incident_basis(case)
            delta = np.array(case.period)/(2*settings.grid)
            x = torch.tensor((np.arange(probe_grid)+.5)*case.period[0]/probe_grid-delta[0], dtype=torch.float64, device=device)
            ny = probe_grid if case.dimensions == 2 else 1
            y = torch.tensor((np.arange(ny)+.5)*case.period[1]/ny-delta[1], dtype=torch.float64, device=device)
            theta, phi = np.deg2rad([case.theta, case.phi])
            kt = np.sqrt(case.incident)*np.sin(theta)*np.array([np.cos(phi), np.sin(phi)])
            correction = np.exp(1j*2*np.pi/case.wavelength*np.dot(kt, delta))
            result = []
            for pol in range(2):
                sim.source_planewave(amplitude=source[:2, pol].tolist(), direction="forward", notation="xy")
                rows = []
                for li, layer in enumerate(case.layers):
                    for fraction in (.25, .5, .75):
                        e, h = sim.field_xy(li, x, y, z_prop=layer.thickness*fraction)
                        value = torch.stack((torch.stack(e, -1), torch.stack(h, -1)), -2)
                        rows.append(value.cpu().numpy().reshape(-1, 2, 3)*correction)
                result.append(rows)
            info = {"torcwa": version("torcwa"), "torch": torch.__version__, "cuda": torch.version.cuda,
                    "gpu": torch.cuda.get_device_properties(device).name, "device": str(device),
                    "precision": "complex128", "tf32": False}
            return np.asarray(result), info
    finally:
        torch.backends.cuda.matmul.allow_tf32 = previous_tf32


def run(folder):
    study = read_json(folder/"study.json")
    output = {"created_utc": datetime.now(timezone.utc).isoformat(), "host": platform.platform(),
              "scope": "torcwa GPU versus grcwa CPU, matched native Laurent operator, nominal internal E/H probes",
              "tolerance_relative": 1e-6, "cases": []}
    for rec in study["cases"]:
        entry = rec["entries"][rec["final_entry"]]
        settings = SolverSettings(**entry["settings"])
        case = resolve(rec["definition"], "nominal", {}, settings)
        values, software = fields(case, settings, entry["probe_grid"])
        with np.load(folder/f"{case.id}-fields.npz") as saved:
            errors = field_changes(saved["fields"][rec["final_entry"]], values, saved["boundary_band"])
        if not np.isfinite(values).all():
            raise ValueError(f"Non-finite torcwa near field: {case.id}")
        row = {"case": case.id, "errors": errors, "status": "PASS" if max(errors["relative_E_all"], errors["relative_H_all"]) <= 1e-6 else "FAIL"}
        output["cases"].append(row)
        output["software"] = software
        np.savez_compressed(folder/f"{case.id}-torcwa-fields.npz", fields=values)
        write_json(folder/"cross-framework.json", output)
        print(case.id, row, flush=True)
    lines = ["# Internal-field comparison between frameworks", "",
             "torcwa GPU and grcwa CPU use identical Laurent material sampling, rectangular harmonics, "
             "source electric amplitudes, physical probe positions and phase origins. "
             "Agreement of the discrete solutions is separate from Fourier convergence.", "",
             "| Case | Relative E difference | Relative H difference | Status |", "| --- | --- | --- | --- |"]
    lines += [f"| {r['case']} | {r['errors']['relative_E_all']:.3g} | {r['errors']['relative_H_all']:.3g} | {r['status']} |" for r in output["cases"]]
    lines += ["", "See `cross-framework.json` for GPU provenance and separate bulk/boundary-band metrics."]
    (folder/"CROSS_FRAMEWORK.md").write_text("\n".join(lines)+"\n", encoding="utf-8")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=ROOT/"results/nearfield")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        run(args.folder)


if __name__ == "__main__":
    main()
