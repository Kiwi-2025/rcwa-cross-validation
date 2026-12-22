"""Execute only the Lumerical jobs in the exported Rayleigh plans."""
from dataclasses import asdict
import json
import sys
from pathlib import Path
import time
import numpy as np
from rcwa_cv.validation import rayleigh as r
from rcwa_cv.solvers import lumerical as lum


def main():
    root = Path(".runs/rayleigh")
    errors = []
    with lum.session() as fdtd:
        print(fdtd.version(), flush=True)
        for cid in sys.argv[1:] or r.CASES:
            if cid not in r.CASES:
                raise ValueError(cid)
            layout = None
            folder = root if cid == "B01" else root / cid
            plan = json.loads((folder / "plan.json").read_text())
            settings = r.SolverSettings(**plan["settings"])
            for i, (point, jobs) in enumerate(r.sweep(settings, cid)):
                group = {}
                for name, case in jobs.items():
                    stem = r.stem(settings, i, name, cid)
                    mat = folder / (stem + ".mat")
                    script = (folder / (stem + ".lsf")).read_text()
                    assert script == lum.diagnostic_script(case, settings, mat.resolve())
                    start = time.monotonic()
                    try:
                        if mat.exists():
                            result = lum.import_mat(case, mat)
                        else:
                            prefix, tail = script.split('set("frequency center",')
                            if layout == prefix:
                                freq = tail.split(";", 1)[0]
                                commands = script[script.index('run("RCWA");'):]
                                fdtd.eval('switchtolayout;setnamed("RCWA","frequency center",'
                                          + freq + ";\n" + commands)
                            else:
                                fdtd.eval(script)
                                layout = prefix
                            assert mat.stat().st_size > 0
                            datasets = [fdtd.getv(k) for k in ("power","amplitudes","totals","modes","fields")]
                            result = lum.normalize(case, *datasets, {})
                        if not all(np.isfinite(x).all() for x in (result.power,result.totals,result.amplitude)):
                            raise ValueError("nonfinite data")
                        group[name] = result
                        print(stem, round(time.monotonic()-start, 2), flush=True)
                    except Exception as e:
                        layout = None
                        print("FAILED", stem, repr(e), flush=True)
                        errors.append(stem)
                        if len(errors) >= 4:
                            raise
                if len(group) == len(jobs):
                    data = dict(**point, settings=asdict(settings), lumerical=r.diagnose(point,group))
                    r.write_json(folder / (r.stem(settings,i,"lum",cid)+".json"), data)
    print("Failures", errors, flush=True)
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(main())
