"""Validate the completed Lumerical suite and retain all forward and reverse metrics."""
import csv
import json
from pathlib import Path
import numpy as np
from solver_bars import OUT, r


def export():
    root = Path(".runs/rayleigh")
    records = []
    jobs = []
    for cid in r.CASES:
        folder = root if cid == "B01" else root / cid
        plan = json.loads((folder/"plan.json").read_text())
        settings = r.SolverSettings(**plan["settings"])
        for i, p in enumerate(plan["points"]):
            record = json.loads((folder/(r.stem(settings, i, "lum", cid)+".json")).read_text())
            lum = record["lumerical"]
            assert set(lum["energy"]) == set(p["jobs"])
            assert all(record[k] == v for k,v in p.items() if k != "jobs")
            records.append(record)
            for name,job in p["jobs"].items():
                mat = (folder/job["script"]).with_suffix(".mat")
                assert mat.stat().st_size > 0
                z = lum["energy"][name]
                jobs.append([cid, mat.name, name, job["wavelength_nm"], job["theta_deg"],
                             job["phi_deg"], *z["R"], *z["T"], z["conservation_or_passivity_error"],
                             z["order_sum_error"], z["amplitude_power_error"],
                             *lum["reciprocity_abs"].get(name, ["",""])])
    assert len(records) == 352 and len(set(j[1] for j in jobs)) == len(jobs) == 460
    OUT.mkdir(exist_ok=True, parents=True)
    r.write_json(OUT/"lumerical.json", records)
    with (OUT/"lumerical.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["case","file","job","wavelength_nm","theta_deg","phi_deg","Rs","Rp","Ts","Tp",
                         "balance_or_passivity_error","order_sum_error","amplitude_power_error",
                         "reciprocity_s","reciprocity_p"])
        writer.writerows(jobs)
    print(len(jobs), "jobs")
    for key in (10,11,12):
        row=max(jobs,key=lambda j:j[key])
        print(row[1], row[key])
    for name in ("reverse_T0","reverse_order"):
        print(name,max((max(j[-2:]),j[1]) for j in jobs if j[2]==name))


if __name__ == "__main__":
    export()
