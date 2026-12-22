"""Serial CPU comparison of the exported Rayleigh forward jobs. No GPU backend."""
import json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from rcwa_cv.validation import rayleigh as r
from rcwa_cv.solvers import meent_cpu, grcwa_cpu


def main():
    root = Path(".runs/rayleigh")
    for cid in r.CASES:
        folder = root if cid == "B01" else root / cid
        plan = json.loads((folder / "plan.json").read_text())
        settings = r.SolverSettings(**plan["settings"])
        for i, (point, jobs) in enumerate(r.sweep(settings, cid)):
            case = jobs["forward"]
            lum = folder / (r.stem(settings, i, "lum", cid) + ".json")
            record = json.loads(lum.read_text())
            assert all(record[k] == v for k, v in point.items())
            path = folder / (r.stem(settings, i, "cpu", cid) + ".json")
            if path.exists():
                continue
            for solver, module in (("meent", meent_cpu), ("grcwa", grcwa_cpu)):
                result = module.solve(case, settings)
                if not all(np.isfinite(a).all() for a in (result.totals, result.amplitude, result.power)):
                    raise ValueError(f"Nonfinite {cid} {i} {solver}")
                record[solver] = r.diagnose(point, {"forward": result})
                record[solver]["metadata"] = result.metadata
            r.write_json(path, record)
            print(cid, i, flush=True)


if __name__ == "__main__":
    with threadpool_limits(limits=1):
        main()
