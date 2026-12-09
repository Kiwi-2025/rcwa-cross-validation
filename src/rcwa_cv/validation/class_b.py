"""Independently refine each solver for the one-dimensional periodic cases."""
from contextlib import contextmanager, nullcontext
from dataclasses import asdict, replace
import re
from time import perf_counter

import numpy as np
from threadpoolctl import threadpool_limits

from rcwa_cv.case_loader import catalog, load_case, points, resolve
from rcwa_cv.conventions import wavevectors
from rcwa_cv.models import SolverSettings
from rcwa_cv.reporting.benchmark import optical_data, read_sample
from rcwa_cv.reporting.tables import POWER_METRICS
from rcwa_cv.runner import configure
from rcwa_cv.solvers import adapter, lumerical
from rcwa_cv.storage import read_json, write_json
from rcwa_cv.validation.compare import differences, meets
from rcwa_cv.validation.physics import checks


MAGNITUDE = 2.5e-4
PHASE = 0.25


def refinement_plan(case_id, solver=None):
    if case_id == "B06":
        plan = {"order": (4, 8, 12, 18, 27), "grid": (64, 128, 256, 512, 1024)}
    elif case_id == "B04":
        orders = (8, 16, 24, 36, 54, 81, 108)
        plan = {"order": orders, "grid": (2560, 5120, 10240), "slices": (8, 16, 32, 64, 128)}
    else:
        orders = (8, 16, 24, 36, 54, 81, 120, 168, 224, 288)
        plan = {"order": orders, "grid": (1024, 2048, 4096, 8192, 16384)}
    if solver == "spectra":
        # Keep every independent order/grid combination valid for the adapter.
        minimum = 4 * max(plan["order"]) + 1
        plan["grid"] = tuple(grid for grid in plan["grid"] if grid >= minimum)
    return plan


def power_converged(delta):
    return (delta.get("independent_native_mesh", True) and delta["complete"]
            and max(delta[key] for key in POWER_METRICS) <= MAGNITUDE)


def full_converged(delta, phase_tolerance=PHASE):
    return delta.get("independent_native_mesh", True) and meets(delta, MAGNITUDE, phase_tolerance)


def lumerical_mode(case_id):
    if case_id in ("B02", "B05"):
        return "2D Li factorization"
    return "2D staircase polygon" if case_id == "B04" else "3D single ky sector"


def lumerical_in_plane(case, settings, fdtd, *, use_li=True):
    """Put the periodic direction along native y for Lumerical's 2D Li rule."""
    if case.theta != 0 or case.phi != 0:
        raise ValueError("This coordinate transform is defined for normal incidence.")
    script = lumerical.build_script(case, settings, match_fourier_order=True)
    script = script.replace('set("simulation region","3D");', 'set("simulation region","2D X-normal");')
    script = re.sub(r'set\("(mesh cells )?([xy])( span)?"',
                    lambda m: f'set("{m[1] or ""}{"y" if m[2] == "x" else "x"}{m[3] or ""}"', script)
    inactive = ("max number ku", "max number kv", "k vectors domain", "angle phi", "mesh cells x")
    script = "\n".join(line for line in script.splitlines() if all(name not in line for name in inactive))
    options = [f'setnamed("RCWA","max number k vectors",{settings.order});',
               f'setnamed("RCWA","use li factorization",{int(use_li)});']
    fdtd.eval(script.replace('run("RCWA");', '\n'.join([*options, 'run("RCWA");']), 1))
    power, amplitudes, totals, modes, fields = [
        fdtd.getv(key) for key in ("power", "amplitudes", "totals", "modes", "fields")
    ]
    for dataset in (power, amplitudes, modes, fields):
        dataset["n"], dataset["m"] = dataset["m"], dataset["n"]
        if "kx" in dataset:
            dataset["kx"], dataset["ky"] = dataset["ky"], dataset["kx"]
    for side in "RT":
        power[f"{side}s_power"], power[f"{side}p_power"] = power[f"{side}p_power"], power[f"{side}s_power"]
        totals[f"{side}s"], totals[f"{side}p"] = totals[f"{side}p"], totals[f"{side}s"]
    # The coordinate permutation swaps s/p incidence and the Cartesian field
    # components. Negate both mapped columns for the native incident s sign.
    native_fields = dict(fields)
    for offset in "fb":
        for target, source in (("s", "p"), ("p", "s")):
            for original, rotated in (("x", "y"), ("y", "x")):
                fields[f"ek{original}_{offset}{target}"] = -native_fields[f"ek{rotated}_{offset}{source}"]
    return lumerical.normalize(case, power, amplitudes, totals, modes, fields,
                               {"numerical_mode": lumerical_mode(case.id)})


def lumerical_result(case, settings, fdtd, *, force_3d=False):
    if case.id in ("B02", "B05"):
        return lumerical_in_plane(case, settings, fdtd)
    # The grating is invariant in y. Use a bookkeeping period small enough for
    # circular truncation to retain precisely the coupled ky sector.
    px, py = case.period
    case = replace(case, period=(px, min(py, px / (4 * settings.order + 4))))
    polygon = case.id == "B04" and not force_3d
    model = replace(case, layers=tuple(replace(layer, shapes=()) for layer in case.layers)) if polygon else case
    script = lumerical.build_script(model, settings, match_fourier_order=True)
    if case.id == "B04" and not force_3d:
        h = case.thickness * .5e-9
        z = -h
        right = []
        for layer in case.layers:
            x = layer.shapes[0].width * .5e-9
            upper = z + layer.thickness * 1e-9
            right.extend([(x, z), (x, upper)])
            z = upper
        boundary = right + [(-x, z) for x, z in reversed(right)]
        vertices = ";".join(f"{x:.17g},{z:.17g}" for x, z in boundary)
        shape = f"""addpoly;
set("name","taper");
set("vertices",[{vertices}]);
set("z span",{2 * case.period[1] * 1e-9:.17g});
set("first axis","x");
set("rotation 1",90);
set("z",{h:.17g});
set("material","<Object defined dielectric>");
set("index",{case.layers[0].shapes[0].epsilon.real**.5:.17g});
"""
        script = script.replace("addrcwa;", shape + "addrcwa;", 1)
        script = script.replace('set("simulation region","3D");', 'set("simulation region","2D Y-normal");')
        inactive = ("max number ku", "max number kv", "k vectors domain", "angle phi", "mesh cells y")
        script = "\n".join(line for line in script.splitlines() if all(p not in line for p in inactive))
        options = [f'setnamed("RCWA","max number k vectors",{settings.order});',
                   'setnamed("RCWA","use li factorization",0);']
    else:
        options = ['setnamed("RCWA","k vectors domain","circular");',
                   f'setnamed("RCWA","max number k vectors",{2 * settings.order + 1});']
    nonzero_orders = np.array([(m, 0) for m in range(-settings.order, settings.order + 1) if m])
    needs_phase_shift = (wavevectors(case, nonzero_orders)[1] > 1e-10).any()
    if needs_phase_shift and not polygon:
        options.append('setnamed("RCWA","report index",1);')
        script += '\nprofile = getresult("RCWA","index"); sampled_x = profile.x;'
    script = script.replace('run("RCWA");', '\n'.join([*options, 'run("RCWA");']), 1)
    fdtd.eval(script)
    datasets = [fdtd.getv(key) for key in ("power", "amplitudes", "totals", "modes", "fields")]
    mode = lumerical_mode(case.id) if polygon else "3D single ky sector"
    result = lumerical.normalize(case, *datasets, {"numerical_mode": mode})
    if not needs_phase_shift:
        return result
    if polygon:
        samples = settings.grid
    else:
        x = np.asarray(fdtd.getv("sampled_x")).ravel()
        if len(x) < 2 or not np.allclose(np.diff(x), case.period[0] * 1e-9 / len(x), rtol=1e-6, atol=0):
            raise ValueError("Phase alignment requires a uniform native x mesh.")
        samples = len(x)
    result.metadata["phase_mesh_samples"] = samples
    result.amplitude *= np.exp(-1j * np.pi * result.orders[:, 0] / samples)[None, :, None, None]
    if polygon:
        lookup = {m: i for i, (m, n) in enumerate(result.orders) if n == 0}
        for m in range(1, settings.order + 1):
            pos, neg = lookup[m], lookup[-m]
            symmetric = np.diagonal(result.amplitude[:, pos] * result.amplitude[:, neg].conj(), axis1=1, axis2=2)
            strong = (result.propagating[:, pos] & result.propagating[:, neg])[:, None] & (abs(symmetric) > 1e-6)
            if (abs(symmetric.imag[strong]) > 1e-7 * abs(symmetric[strong])).any():
                raise ValueError("B04 phases are inconsistent with the requested uniform x mesh.")
    return result


def solve_point(backend, spec, variant, point, settings, fdtd, *, li=False):
    case = resolve(spec, variant, point, settings)
    start = perf_counter()
    if fdtd is not None:
        result = lumerical_result(case, settings, fdtd)
    else:
        result = backend.solve(case, settings, **({"li_factorization": True} if li else {}))
    native = np.asarray(result.metadata.get("native_orders", result.orders))
    expected = {(m, 0) for m in range(-settings.order, settings.order + 1)}
    if {tuple(order) for order in native} != expected:
        raise ValueError(f"Unexpected Fourier basis at {settings}: {len(native)} orders.")
    physics = checks(result, case.lossy)
    if (not all(np.isfinite(v) for v in physics.values())
            or any(not np.isfinite(v).all() for v in (result.totals, result.power, result.amplitude))):
        raise ValueError("Non-finite simulation result.")
    return {
        "settings": asdict(settings), "fourier_bounds": [settings.order, 0], "wall_seconds": perf_counter() - start,
        "numerical_mode": result.metadata.get("numerical_mode", "native"),
        "phase_mesh_samples": result.metadata.get("phase_mesh_samples"), "physics": physics,
        **{key: result.metadata[key] for key in ("peak_allocated_bytes", "compute_seconds")
           if key in result.metadata},
        **optical_data(result),
    }


def refinement_difference(axis, coarse, fine):
    old_grid, new_grid = coarse["phase_mesh_samples"], fine["phase_mesh_samples"]
    independent = (old_grid is None or new_grid is None
                   or (old_grid != new_grid if axis == "grid" else old_grid == new_grid))
    return {"axis": axis, "coarse_settings": coarse["settings"], "fine_settings": fine["settings"],
            "coarse_native_grid": old_grid, "independent_native_mesh": independent,
            **differences(read_sample(coarse), read_sample(fine))}


def refine(backend, spec, variant, point, plan, fdtd, *, upper_axes=(), starting_values=None,
           phase_tolerance=PHASE):
    samples = {}

    def sample(settings):
        if settings not in samples:
            samples[settings] = solve_point(backend, spec, variant, point, settings, fdtd)
        return samples[settings]

    indices = dict.fromkeys(plan, 1)
    for axis in upper_axes:
        indices[axis] = len(plan[axis]) - 1
    for axis, value in (starting_values or {}).items():
        indices[axis] = plan[axis].index(value)
    while True:
        fine = SolverSettings(**{"slices": 1} | {axis: values[indices[axis]] for axis, values in plan.items()})
        primary = sample(fine)
        checks_by_axis = []
        advance = []
        for axis, values in plan.items():
            previous = replace(fine, **{axis: values[indices[axis] - 1]})
            check = refinement_difference(axis, sample(previous), primary)
            checks_by_axis.append(check)
            if not check["independent_native_mesh"] and indices["grid"] + 1 < len(plan["grid"]):
                advance.append((True, float("inf"), "grid"))
            elif not full_converged(check, phase_tolerance) and indices[axis] + 1 < len(values):
                advance.append((not check["complete"], max(
                    (check["max_phase_deg"] or 0) / phase_tolerance,
                    max(check[key] for key in (*POWER_METRICS, "max_amplitude")) / MAGNITUDE),
                    axis))
        if not advance:
            break
        indices[max(advance)[-1]] += 1
    valid = max(primary["physics"].values()) <= 1e-6
    return {
        "sample": primary, "refinements": checks_by_axis,
        "power_converged": valid and all(power_converged(check) for check in checks_by_axis),
        "full_converged": valid and all(full_converged(check, phase_tolerance) for check in checks_by_axis),
        "solves": len(samples),
    }


@contextmanager
def lumerical_resources():
    with lumerical.session() as fdtd:
        fdtd.eval('saved_rcwa_mode = getresource("RCWA","run within design environment");')
        fdtd.eval('setresource("RCWA","run within design environment",1);')
        try:
            yield fdtd
        finally:
            fdtd.eval('setresource("RCWA","run within design environment",saved_rcwa_mode);')


def run_cases(cache, solver, selected, point_indices=None):
    from .study import cache_case

    configure()
    backend = adapter(solver)
    with threadpool_limits(limits=4, user_api="blas"), (
        lumerical_resources() if solver == "lumerical" else nullcontext()
    ) as fdtd:
        software = backend.probe()
        if fdtd is not None:
            software["build"] = fdtd.version()
        print(solver, software, flush=True)
        paths = [catalog(case_id)[0] for case_id in selected] if selected else catalog("B")
        for path in paths:
            spec = load_case(path)
            case_id = spec["id"]
            cache_case(cache, spec)
            plan = refinement_plan(case_id, solver)
            upper_axes = ()
            if case_id == "B04" and solver != "meent":
                upper_axes = ("order", "slices")
            elif case_id == "B05" and solver in ("grcwa", "torcwa"):
                upper_axes = ("order", "grid")
            for i, (variant, point) in enumerate(points(spec, "quick")):
                if point_indices is not None and i not in point_indices:
                    continue
                record = cache / solver / case_id / f"{i:02d}.json"
                starts = {"order": 288, "grid": 4096} if (
                    solver == "lumerical" and case_id == "B01" and i in (0, 2)
                ) else None
                if record.is_file():
                    saved = read_json(record)
                    same_mode = saved["sample"].get("numerical_mode") == lumerical_mode(case_id)
                    uses_verified_grid = starts is None or saved["sample"]["settings"]["grid"] >= starts["grid"]
                    same_run = (saved["variant"], saved["point"], saved["software"]) == (variant, point, software)
                    if same_run and (solver != "lumerical" or (same_mode and uses_verified_grid)):
                        continue
                print(solver, case_id, i, "refining", flush=True)
                initial = () if case_id == "B04" and solver == "lumerical" and i == 3 else upper_axes
                complete = refine(backend, spec, variant, point, plan, fdtd,
                                  upper_axes=initial, starting_values=starts)
                complete.update(point=point, variant=variant, software=software)
                write_json(record, complete)
                print(solver, case_id, i, complete["sample"]["settings"],
                      "full" if complete["full_converged"] else
                      "power" if complete["power_converged"] else "limit", flush=True)


def refine_b03_phase(spec, solvers):
    # The weak zero-order cross-polarized reflection at 920 nm merits a
    # narrower phase convergence check than the study-wide threshold.
    i = next(i for i, entry in enumerate(solvers["meent"]) if entry["point"]["wavelength_nm"] == 920)
    original = solvers["meent"][i]
    threshold = 0.05
    with threadpool_limits(limits=4, user_api="blas"):
        refined = refine(adapter("meent"), spec, original["variant"], original["point"],
                         refinement_plan("B03"), None, phase_tolerance=threshold)
    if not refined["full_converged"]:
        raise RuntimeError("The tighter B03 phase check did not satisfy the refinement criteria.")
    refined.update(point=original["point"], variant=original["variant"], software=original["software"],
                   phase_refinement_tolerance_deg=threshold)
    solvers["meent"][i] = refined
