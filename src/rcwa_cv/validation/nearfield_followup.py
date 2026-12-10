"""Checkpointed higher-order follow-up; original pilot measurements are retained."""
from argparse import ArgumentParser
from dataclasses import asdict, replace
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import platform

import numpy as np
from threadpoolctl import threadpool_limits

from ..case_loader import ROOT, catalog, load_case, resolve
from ..models import SolverSettings
from ..storage import read_json, write_json
from .nearfield import evaluate, field_changes
from .nearfield_cache import scattering_cache


PLANS = {
    "B01": {"orders": [16, 24, 32, 48, 64, 96, 128], "grid": 4096, "xy": 2048, "nz": 64},
    "B05": {"orders": [16, 24, 32, 48, 64, 96, 128, 192, 256, 384, 512], "grid": 8192, "xy": 4096, "nz": 128},
    "C01": {"orders": [5, 7, 9, 11, 13, 15, 17, 19, 21], "grid": 768, "xy": 768, "nz": 48},
    "C05": {"orders": [5, 7, 9, 11, 13, 15, 17, 19, 21], "grid": 768, "xy": 768, "nz": 48},
}


def same_measurement(left, right):
    """Allow a longer order ladder to reuse identical physical measurements."""
    keys = ("case_definition", "settings", "xy", "nz")
    if any(left.get(k) != right.get(k) for k in keys):
        return False
    if left.get("numerical_mode", "native Laurent") != right.get("numerical_mode", "native Laurent"):
        return False
    for name in ("nearfield.py", "nearfield_li.py"):
        if left["code_sha256"].get(name) != right["code_sha256"].get(name):
            return False
    return True


def run(name, output, *, li=False):
    output.mkdir(parents=True, exist_ok=True)
    spec, plan = load_case(catalog(name)[0]), PLANS[name]
    evaluator = evaluate
    source_files = [Path(__file__), Path(__file__).with_name("nearfield.py"), Path(__file__).with_name("nearfield_cache.py")]
    if li:
        if name not in ("B01", "B05"):
            raise ValueError("Li reconstruction applies only to the 1D cases.")
        from .nearfield_li import evaluate_li
        evaluator = evaluate_li
        plan = dict(plan, orders=[16, 24, 32, 48, 64, 96, 128, 192, 256, 384, 512, 768, 1024], grid=8192, xy=8192, nz=128)
        source_files.append(Path(__file__).with_name("nearfield_li.py"))
    signature = {"case_definition": spec, "plan": plan,
                 "code_sha256": {p.name: sha256(p.read_bytes()).hexdigest()
                                  for p in source_files}, "numerical_mode": "Li with continuous-Dx reconstruction" if li else "native Laurent"}
    record = {**signature, "case": name, "host": platform.platform(),
              "created_utc": datetime.now(timezone.utc).isoformat(), "status": "RUNNING", "order_steps": []}

    def measured(label, settings, xy=plan["xy"], nz=plan["nz"]):
        json_path, array_path = output/f"{name}-{label}.json", output/f"{name}-{label}.npz"
        identity = {**signature, "settings": asdict(settings), "xy": xy, "nz": nz}
        if json_path.exists() and array_path.exists():
            saved = read_json(json_path)
            if not same_measurement(saved["identity"], identity):
                raise ValueError(f"Changed cache identity: {json_path}; choose a new output directory.")
            with np.load(array_path) as f:
                return saved["measurement"], f["fields"], f["mask"]
        print(name, label, asdict(settings), xy, nz, flush=True)
        case = resolve(spec, "nominal", {}, settings)
        with scattering_cache():
            entry, fields, mask = evaluator(case, settings, field_grid=xy, z_nodes=nz, absorption_method="fft_quadrature")
        np.savez_compressed(array_path, fields=fields, mask=mask)
        write_json(json_path, {"identity": identity, "measurement": entry})
        print(name, label, "absorption_error", max(p["absorption_error"] for p in entry["polarizations"]), flush=True)
        return entry, fields, mask

    previous, consecutive = None, 0
    for order in plan["orders"]:
        settings = SolverSettings(order, plan["grid"], 1)
        sample, fields, mask = measured(f"order-{order}", settings)
        row = {"order": order, "measurement": sample}
        if previous is not None:
            delta = field_changes(previous, fields, mask)
            row["field_change"] = delta
            ok = max(delta["relative_E_all"], delta["relative_H_all"]) <= 1e-2
            consecutive = consecutive + 1 if ok else 0
            print(name, "field_change", order, delta, flush=True)
        previous = fields
        record["order_steps"].append(row)
        write_json(output/f"{name}-summary.json", record)
        if consecutive >= 2:
            break
    record["nearfield_order_converged"] = consecutive >= 2
    record["final_settings"] = asdict(settings)
    checks = []
    for label, setting, xy, nz in (
        ("material-grid", replace(settings, grid=plan["grid"]//2), plan["xy"], plan["nz"]),
        ("xy-quadrature", settings, plan["xy"]//2, plan["nz"]),
        ("z-quadrature", settings, plan["xy"], plan["nz"]//2)):
        other, probes, _ = measured(label, setting, xy, nz)
        delta = field_changes(probes, fields, mask)
        change = max(abs(a["volume_absorption"]-b["volume_absorption"])
                     for a, b in zip(other["polarizations"], sample["polarizations"], strict=True))
        checks.append({"axis": label, "field_change": delta, "absorption_change": change, "measurement": other})
    record["refinements"] = checks
    record["nearfield_mesh_converged"] = max(checks[0]["field_change"]["relative_E_all"], checks[0]["field_change"]["relative_H_all"]) <= 1e-2
    record["quadrature_and_mesh_converged"] = all(c["absorption_change"] <= 2.5e-4 for c in checks)
    # Apply physical checks to every checked setting, not just the final one.
    samples = [r["measurement"] for r in record["order_steps"][-3:]] + [c["measurement"] for c in checks]
    record["absorption_pass"] = all(p["absorption_error"] <= 1e-3 and all(l["volume_flux_error"] <= 1e-3 for l in p["layers"])
                                    for s in samples for p in s["polarizations"])
    record["horizontal_boundary_pass"] = all(max(j["relative_Et_jump"], j["relative_Ht_jump"]) <= 1e-7
                                             for s in samples for p in s["polarizations"] for j in p["interfaces"])
    record["status"] = "PASS" if all(record[k] for k in ("nearfield_order_converged", "nearfield_mesh_converged", "quadrature_and_mesh_converged", "absorption_pass", "horizontal_boundary_pass")) else "UNVERIFIED"
    write_json(output/f"{name}-summary.json", record)
    print(name, record["status"], flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=PLANS, required=True)
    parser.add_argument("--output", type=Path, default=ROOT/".runs/nearfield-followup")
    parser.add_argument("--li", action="store_true", help="Use the separate 1D Li/continuous-Dx mode.")
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        run(args.case, args.output, li=args.li)


if __name__ == "__main__":
    main()
