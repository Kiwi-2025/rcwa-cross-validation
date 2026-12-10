"""GPU cross-check of the final native-Laurent follow-up probe fields."""
from argparse import ArgumentParser
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic, sleep

import numpy as np
from threadpoolctl import threadpool_limits

from ..case_loader import ROOT, resolve
from ..models import SolverSettings
from ..storage import read_json, write_json
from .nearfield import field_changes
from .nearfield_cross import fields


def main():
    import torch

    # Import torch before limiting BLAS pools: CUDA eigensolvers can also use
    # CPU work, and late-loaded torch otherwise starts another large pool.
    torch.set_num_threads(2)
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=ROOT/".runs/nearfield-followup")
    parser.add_argument("--wait", type=int, default=0, help="Maximum seconds to wait for each running case.")
    args = parser.parse_args()
    output = {"created_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "final native Laurent settings; B05 Li reconstruction is excluded", "cpu_threads": 2, "cases": []}
    with threadpool_limits(limits=2):
        for name in ("B01", "C01", "C05"):
            record = read_json(args.cache/f"{name}-summary.json")
            deadline = monotonic()+args.wait
            while record["status"] == "RUNNING" and monotonic() < deadline:
                sleep(10)
                record = read_json(args.cache/f"{name}-summary.json")
            if record["status"] == "RUNNING":
                raise RuntimeError(f"{name} refinements have not finished")
            settings = SolverSettings(**record["final_settings"])
            case = resolve(record["case_definition"], "nominal", {}, settings)
            gpu, software = fields(case, settings)
            with np.load(args.cache/f"{name}-order-{settings.order}.npz") as f:
                errors = field_changes(f["fields"], gpu, f["mask"])
            row = {"case": name, "settings": record["final_settings"], "errors": errors,
                   "status": "PASS" if max(errors["relative_E_all"], errors["relative_H_all"]) <= 1e-6 else "FAIL"}
            output["cases"].append(row)
            output["software"] = software
            np.savez_compressed(args.cache/f"{name}-torcwa-final.npz", fields=gpu)
            write_json(args.cache/"cross-native.json", output)
            print(row, flush=True)
    if any(row["status"] != "PASS" for row in output["cases"]):
        raise RuntimeError("High-order cross-framework fields disagree")


if __name__ == "__main__":
    main()
