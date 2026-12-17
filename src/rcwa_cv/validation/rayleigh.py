"""Opt-in B01 Rayleigh diagnostics. The default action only writes input files."""
import argparse
from dataclasses import asdict, replace
import json
from pathlib import Path

import numpy as np

from ..case_loader import catalog, load_case, resolve
from ..conventions import CUTOFF_TOLERANCE, wavevectors
from ..models import SolverSettings
from ..solvers import lumerical, spectra_rcwa
from .compare import differences
from .physics import checks


def sweep(settings):
    base = resolve(load_case(catalog("B01")[0]), "nominal", {}, settings)
    if base.lossy or base.theta or base.phi or base.dimensions != 1:
        raise ValueError("Expected the lossless normal-incidence B01 grating.")
    # Negative orders allow the reciprocal source to use positive kx at phi=0.
    for port, m in ((1, -2), (0, -1), (1, -1)):
        index = np.sqrt((base.incident, base.exit)[port])
        cutoff = base.period[0] * index / abs(m)
        for delta in (-1., -.1, -.01, -.001, .001, .01, .1, 1.):
            case = replace(base, wavelength=float(cutoff + delta))
            kxy, kz2 = wavevectors(case, np.array([[m, 0]]))
            q = float(kz2[port, 0])
            if abs(q) <= CUTOFF_TOLERANCE or (q > 0) != (delta < 0):
                raise ValueError("Ambiguous cutoff sample.")
            # Mirror in z for transmission. The return order m cancels -mG.
            back = replace(case, incident=case.exit, exit=case.incident,
                           layers=case.layers[::-1])
            jobs = {"forward": case, "reverse_T0": back}
            if q > 0:
                theta = float(np.rad2deg(np.arcsin(-kxy[0, 0] / index)))
                jobs["reverse_order"] = replace(back if port else case, theta=theta)
            yield dict(cutoff_nm=float(cutoff), offset_nm=delta, port=port,
                       order=m, kz_squared=q), jobs


def stem(settings, i, name):
    return f"b01_h{settings.order}_g{settings.grid}_{i:02}_{name}"


def prepare(folder, settings):
    folder.mkdir(parents=True, exist_ok=True)
    plan = []
    for i, (point, jobs) in enumerate(sweep(settings)):
        files = {}
        for name, case in jobs.items():
            prefix = stem(settings, i, name)
            script = lumerical.lossless_script(case, settings, folder.resolve() / (prefix + ".mat"))
            (folder / (prefix + ".lsf")).write_text(script, encoding="utf-8")
            files[name] = dict(script=prefix + ".lsf", theta_deg=case.theta,
                               wavelength_nm=case.wavelength, epsilon_in=case.incident)
        plan.append(dict(**point, jobs=files))
    write_json(folder / "plan.json", dict(settings=asdict(settings), points=plan))


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def channel(result, port, m, expected=True):
    i, = np.flatnonzero((result.orders == [m, 0]).all(axis=1))
    if bool(result.propagating[port, i]) != expected:
        raise ValueError(f"Unexpected propagation mask at port {port}, m={m}")
    return result.power[port, i]


def diagnose(point, results):
    rows = {}
    for name, result in results.items():
        rows[name] = dict(R=result.totals[0].tolist(), T=result.totals[1].tolist(),
                          balance=(result.totals.sum(axis=0) - 1).tolist(),
                          **checks(result, lossy=False))
    if "forward" not in results:
        return dict(energy=rows)
    fwd = results["forward"]
    port, m = point["port"], point["order"]
    propagating = point["kz_squared"] > 0
    orders = {str(j): channel(fwd, port, j, propagating).tolist() for j in (m, -m)}
    pairs = [("reverse_T0", 1, 0)]
    if propagating:
        pairs.append(("reverse_order", port, m))
    residuals = {}
    for name, side, order in pairs:
        if name not in results:
            continue
        reverse = channel(results[name], side, order)
        residuals[name] = abs(channel(fwd, side, order) - reverse).tolist()
    return dict(energy=rows, threshold_power=orders, reciprocity_abs=residuals)


def run(folder, settings, manual=False):
    failures = 0
    with lumerical.session():
        for i, (point, jobs) in enumerate(sweep(settings)):
            record = dict(**point, settings=asdict(settings))
            results = {}
            for solver in ("spectra", "lumerical"):
                group = {}
                errors = {}
                for name, case in jobs.items():
                    try:
                        if solver == "spectra":
                            result = spectra_rcwa.solve(case, settings)
                        elif manual:
                            path = folder / (stem(settings, i, name) + ".mat")
                            result = lumerical.import_mat(case, path)
                        else:
                            result = lumerical.solve(case, settings, match_fourier_order=True)
                        if not all(np.isfinite(a).all() for a in
                                   (result.totals, result.power, result.amplitude)):
                            raise ValueError("Non-finite result")
                        group[name] = result
                    except Exception as exc:
                        errors[name] = f"{type(exc).__name__}: {exc}"
                try:
                    record[solver] = dict(errors=errors, **diagnose(point, group))
                    results[solver] = group
                except Exception as exc:
                    errors["diagnostics"] = f"{type(exc).__name__}: {exc}"
                    record[solver] = dict(errors=errors)
                failures += bool(errors)
            if len(results) == 2:
                record["differences"] = {
                    name: differences(results["spectra"][name], results["lumerical"][name],
                                      include_fields=False) for name in jobs
                    if all(name in group for group in results.values())}
            write_json(folder / (stem(settings, i, "results") + ".json"), record)
    if failures:
        raise SystemExit(f"{failures} solver/point failures. Inspect point JSON files.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(".runs/rayleigh"))
    parser.add_argument("--order", type=int, default=16)
    parser.add_argument("--grid", type=int, default=512)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--run", action="store_true")
    action.add_argument("--import-mat", action="store_true")
    args = parser.parse_args()
    if args.order < 2 or args.grid < 4 * args.order + 1:
        parser.error("Require order >= 2 and grid >= 4*order+1.")
    settings = SolverSettings(args.order, args.grid, 1)
    if args.import_mat:
        plan = json.loads((args.output / "plan.json").read_text(encoding="utf-8"))
        if plan["settings"] != asdict(settings):
            parser.error("Use the settings of the exported plan.")
    else:
        prepare(args.output, settings)
    if args.run or args.import_mat:
        run(args.output, settings, args.import_mat)


if __name__ == "__main__":
    main()
