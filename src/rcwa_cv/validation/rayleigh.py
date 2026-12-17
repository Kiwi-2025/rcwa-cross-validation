"""Opt-in periodic Rayleigh diagnostics. The default action only writes input files."""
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


CASES = tuple(f"{family}{i:02}" for family in "BC" for i in range(1, 7))


def thresholds(base):
    """Group coincident positive roots of |k_in_parallel + lambda G|² = epsilon."""
    incident = wavevectors(base, np.zeros((1, 2)))[0][0]
    groups = {}
    for port, eps in enumerate((base.incident, base.exit)):
        if base.dimensions == 1:
            orders = [(m, 0) for m in (-1, 1)]
            if port or base.incident == base.exit:
                orders.extend([(-2, 0), (2, 0)])
        else:
            orders = [(m, n) for m in (-1, 0, 1) for n in (-1, 0, 1) if m or n]
        for m, n in orders:
            g = np.array([m, n]) / base.period
            a, b = g @ g, incident @ g
            # All selected ports have a propagating zeroth order.
            if eps <= incident @ incident:
                raise ValueError("Expected a propagating zeroth order.")
            root = (np.sqrt(b*b + a*(eps - incident @ incident)) - b) / a
            groups.setdefault(round(float(root), 10), []).append((port, m, n))
    return sorted(groups.items())


def sweep(settings, case_id="B01"):
    if case_id not in CASES:
        raise ValueError("Select a periodic B or C case.")
    spec = load_case(catalog(case_id)[0])
    variant = "quarter_shift" if case_id == "C05" else "nominal"
    overrides = dict(spec["variants"].get(variant, {}))
    if case_id == "C04":
        overrides["rotation_deg"] = 45
    base = resolve(spec, variant, overrides, settings)
    axis, scan = next(iter(spec["scan"].items()))
    if axis == "wavelength_nm":
        band = [scan["start"], scan["stop"]]
    elif axis == "normalized_frequency":
        band = [base.period[0] / scan[key] for key in ("stop", "start")]
    else:
        band = [base.wavelength, base.wavelength]
    reciprocal = base.dimensions == 1 and not base.theta and not base.phi and not base.lossy
    for cutoff, channels in thresholds(base):
        port, m, _ = channels[0]
        for delta in (-1., -.1, -.01, -.001, .001, .01, .1, 1.):
            case = replace(base, wavelength=cutoff + delta)
            kxy, kz2 = wavevectors(case, np.array([c[1:] for c in channels]))
            q = [float(kz2[p, i]) for i, (p, _, _) in enumerate(channels)]
            if any(abs(v) <= CUTOFF_TOLERANCE or (v > 0) != (delta < 0) for v in q):
                raise ValueError("Ambiguous cutoff sample.")
            jobs = {"forward": case}
            if reciprocal:
                back = replace(case, incident=case.exit, exit=case.incident,
                               layers=case.layers[::-1])
                jobs["reverse_T0"] = back
                if delta < 0:
                    index = np.sqrt((case.incident, case.exit)[port])
                    theta = float(np.rad2deg(np.arcsin(-kxy[0, 0] / index)))
                    jobs["reverse_order"] = replace(back if port else case, theta=theta)
            yield dict(case_id=case_id, variant=variant, overrides=overrides, lossy=case.lossy,
                       original_axis=axis, original_band_nm=band,
                       within_original_band=band[0] <= case.wavelength <= band[1],
                       cutoff_nm=cutoff, offset_nm=delta, port=port, order=m, kz_squared=q[0],
                       channels=[dict(port=p, m=x, n=y, kz_squared=v)
                                 for (p, x, y), v in zip(channels, q, strict=True)]), jobs


def stem(settings, i, name, case_id):
    tag = case_id.lower()
    if case_id == "B04":
        tag += f"_s{settings.slices}"
    return f"{tag}_h{settings.order}_g{settings.grid}_{i:02}_{name}"


def prepare(folder, settings, case_id="B01"):
    folder.mkdir(parents=True, exist_ok=True)
    plan = []
    for i, (point, jobs) in enumerate(sweep(settings, case_id)):
        files = {}
        for name, case in jobs.items():
            prefix = stem(settings, i, name, case_id)
            target = folder.resolve() / (prefix + ".mat")
            script = lumerical.diagnostic_script(case, settings, target)
            (folder / (prefix + ".lsf")).write_text(script, encoding="utf-8")
            files[name] = dict(script=prefix + ".lsf", theta_deg=case.theta, phi_deg=case.phi,
                               wavelength_nm=case.wavelength, epsilon_in=case.incident)
        plan.append(dict(**point, jobs=files))
    write_json(folder / "plan.json", dict(settings=asdict(settings), points=plan))


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def channel(result, port, m, expected=True, n=0):
    i, = np.flatnonzero((result.orders == [m, n]).all(axis=1))
    if bool(result.propagating[port, i]) != expected:
        raise ValueError(f"Unexpected propagation mask at port {port}, m={m}, n={n}")
    return result.power[port, i]


def diagnose(point, results):
    rows = {}
    for name, result in results.items():
        rows[name] = dict(R=result.totals[0].tolist(), T=result.totals[1].tolist(),
                          **checks(result, lossy=point["lossy"]))
        balance = result.totals.sum(axis=0) - 1
        if point["lossy"]:
            rows[name]["absorption"] = (-balance).tolist()
        else:
            rows[name]["balance"] = balance.tolist()
    if "forward" not in results:
        return dict(energy=rows)
    fwd = results["forward"]
    port, m = point["port"], point["order"]
    propagating = point["kz_squared"] > 0
    orders = {}
    for c in point["channels"]:
        side, x, y = c["port"], c["m"], c["n"]
        key = f"{'RT'[side]}({x},{y})"
        orders[key] = channel(fwd, side, x, propagating, y).tolist()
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


def run(folder, settings, manual=False, case_id="B01"):
    failures = 0
    with lumerical.session():
        for i, (point, jobs) in enumerate(sweep(settings, case_id)):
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
                            path = folder / (stem(settings, i, name, case_id) + ".mat")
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
            write_json(folder / (stem(settings, i, "results", case_id) + ".json"), record)
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(".runs/rayleigh"))
    parser.add_argument("--case", choices=(*CASES, "all"), default="B01")
    parser.add_argument("--order", type=int)
    parser.add_argument("--slices", type=int, default=16)
    parser.add_argument("--grid", type=int, default=512)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--run", action="store_true")
    action.add_argument("--import-mat", action="store_true")
    args = parser.parse_args()
    selected = CASES if args.case == "all" else [args.case]
    failed = []
    for case_id in selected:
        order = args.order if args.order is not None else (16 if case_id.startswith("B") else 3)
        if order < 2 or args.grid < 4 * order + 1 or args.slices < 1:
            parser.error("Require order >= 2, grid >= 4*order+1 and positive slices.")
        settings = SolverSettings(order, args.grid, args.slices if case_id == "B04" else 1)
        folder = args.output if case_id == "B01" else args.output / case_id
        if args.import_mat:
            plan = json.loads((folder / "plan.json").read_text(encoding="utf-8"))
            if plan["settings"] != asdict(settings):
                parser.error(f"Use the settings of the exported {case_id} plan.")
        else:
            prepare(folder, settings, case_id)
        if args.run or args.import_mat:
            count = run(folder, settings, args.import_mat, case_id)
            if count:
                failed.append(f"{case_id} ({count})")
    if failed:
        raise SystemExit("Solver/point failures: " + ", ".join(failed))


if __name__ == "__main__":
    main()
