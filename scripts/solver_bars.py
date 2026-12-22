"""Build a self-contained bilingual-data viewer and reproducible comparison CSV."""
import csv
import json
from pathlib import Path
from rcwa_cv.validation import rayleigh as r

OUT = Path("results/rayleigh_cpu")
NAMES = dict(meent="meent", grcwa="grcwa", torcwa="torcwa", spectra="SPECTRA-RCWA",
             lumerical="Lumerical")


COLORS = dict(meent="#2867D8", grcwa="#008979", torcwa="#8852CC", spectra="#DB535C",
              lumerical="#FFB71B")


def archive():
    for case in json.loads(Path("results/benchmark.json").read_text(encoding="utf8"))["cases"]:
        for i, point in enumerate(case["points"]):
            values = {}
            for solver in NAMES:
                entry = case["solvers"][solver][i]
                assert dict(variant=entry["variant"], **entry["point"]) == point
                sample = entry["sample"]
                values[solver] = {k: sample[k]["total"] for k in "RT"}
            units = {"wavelength_nm":"{} nm", "theta_deg":"θ = {}°", "rotation_deg":"rotation {}°",
                     "shift_nm":"shift {} nm", "normalized_frequency":"P/λ = {}",
                     "radius_nm":"radius {} nm", "variant":"{}"}
            label = " · ".join(units[key].format(val) for key, val in point.items()
                               if key in units and val != "nominal")
            yield dict(case=case["case"], title=case["title"], label=label, values=values)


def current():
    root = Path(".runs/rayleigh")
    for cid in r.CASES:
        folder = root if cid == "B01" else root / cid
        plan = json.loads((folder / "plan.json").read_text())
        settings = r.SolverSettings(**plan["settings"])
        title = r.load_case(r.catalog(cid)[0])["title"]
        for i, p in enumerate(plan["points"]):
            data = json.loads((folder / (r.stem(settings, i, "cpu", cid)+".json")).read_text())
            values = {}
            for name in ("meent", "grcwa", "lumerical"):
                energy = data[name]["energy"]["forward"]
                values[name] = {k: energy[k] for k in "RT"}
            wl = p["jobs"]["forward"]["wavelength_nm"]
            yield dict(case=cid, title=title, label=f"{wl:.6f} nm  ·  Δλ {p['offset_nm']:+g} nm",
                       wavelength_nm=wl, cutoff_nm=p["cutoff_nm"], offset_nm=p["offset_nm"],
                       in_band=p["within_original_band"], values=values)


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    sets = [list(current()), list(archive())]
    assert [len(x) for x in sets] == [352, 80]
    template = Path(__file__).with_name("solver_bars.html").read_text(encoding="utf8")
    (OUT/"index.html").write_text(template.replace("__SETS__", json.dumps(sets, allow_nan=False))
                                  .replace("__COLORS__", json.dumps(COLORS))
                                  .replace("__NAMES__", json.dumps(NAMES)), encoding="utf8")
    with (OUT/"comparison.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["source","case","point","wavelength_nm","cutoff_nm","offset_nm","in_band",
                    "pol","solver","R","T","abs_delta_R_pp","abs_delta_T_pp"])
        for source, rows in zip(("Rayleigh CPU", "published"), sets):
            for row in rows:
                ref = row["values"]["lumerical"]
                for solver, values in row["values"].items():
                    for j, pol in enumerate("sp"):
                        w.writerow([source, row["case"], row["label"],
                                    *(row.get(k, "") for k in ("wavelength_nm","cutoff_nm","offset_nm","in_band")),
                                    pol, NAMES[solver], values["R"][j], values["T"][j],
                                    *(100*abs(values[k][j]-ref[k][j]) for k in "RT")])


if __name__ == "__main__":
    main()
