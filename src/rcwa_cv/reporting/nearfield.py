"""Bind measured near-field evidence to the unified benchmark without widening its scope."""
from hashlib import sha256
from math import isfinite

from ..case_loader import ROOT, load_case, resolve
from ..models import SolverSettings
from ..storage import read_json


THRESHOLDS = {"field_relative": .01, "absorption_absolute": 1e-3,
              "absorption_refinement": 2.5e-4, "tangential_relative": 1e-7,
              "planar_reference_relative": 1e-8, "cross_framework_relative": 1e-6}


def within(value, limit):
    return value is not None and isfinite(value) and 0 <= value <= limit


def physical(samples):
    rows = [p for sample in samples for p in sample["polarizations"]]
    absorption = max(p["absorption_error"] for p in rows)
    layer = max(l["volume_flux_error"] for p in rows for l in p["layers"])
    boundary = max(max(j["relative_Et_jump"], j["relative_Ht_jump"])
                   for p in rows for j in p["interfaces"])
    return {"absorption": all(within(p["absorption_error"], THRESHOLDS["absorption_absolute"]) for p in rows),
            "layer_absorption": all(within(l["volume_flux_error"], THRESHOLDS["absorption_absolute"]) for p in rows for l in p["layers"]),
            "horizontal_boundary": all(within(j[k], THRESHOLDS["tangential_relative"]) for p in rows for j in p["interfaces"]
                                       for k in ("relative_Et_jump", "relative_Ht_jump"))}, {
                "max_absorption_error": absorption, "max_layer_balance_error": layer,
                "max_horizontal_tangential_jump": boundary}


def field_ok(delta):
    return all(within(delta.get(key), THRESHOLDS["field_relative"])
               for key in ("relative_E_all", "relative_H_all"))


def periodic(record):
    """Re-evaluate gates from numerical evidence; a stored PASS label is insufficient."""
    steps, refinements = record["order_steps"], record["refinements"]
    axes = {r["axis"]: r for r in refinements}
    expected = {"material-grid", "xy-quadrature", "z-quadrature"}
    if not expected <= axes.keys():
        raise ValueError("Incomplete independent near-field refinements")
    checks, worst = physical([r["measurement"] for r in steps[-3:]] +
                             [axes[a]["measurement"] for a in sorted(expected)])
    checks["field_order"] = len(steps) >= 3 and all(field_ok(r.get("field_change", {})) for r in steps[-2:])
    checks["field_mesh"] = field_ok(axes["material-grid"]["field_change"])
    checks["absorption_refinement"] = all(within(axes[a]["absorption_change"], THRESHOLDS["absorption_refinement"])
                                              for a in expected)
    final = steps[-1]["measurement"]
    if final["settings"] != record["final_settings"]:
        raise ValueError("Near-field final settings disagree")
    _, final_metrics = physical([final])
    return {"status": "PASS" if all(checks.values()) else "UNVERIFIED", "checks": checks,
            "settings": final["settings"], "quadrature": {k: final[k] for k in ("field_grid", "z_nodes", "probe_grid")},
            "final_metrics": final_metrics, "worst_checked_metrics": worst,
            "last_order_changes": [s["field_change"] for s in steps[-2:]],
            "polarizations": final["polarizations"]}


def verify_artifacts(folder, hashes):
    for relative, expected in hashes.items():
        path = (folder/relative).resolve()
        if not path.is_relative_to(folder.resolve()) or sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Near-field artifact hash mismatch: {path}")


def attach_nearfield(data, root=ROOT):
    folder = root/"results/nearfield"
    pilot_path, followup_path = folder/"study.json", folder/"followup/summary.json"
    for record in data["cases"]:
        record["near_field"] = {"status": "NOT_STUDIED", "scope": "No near-field evidence for this case"}
    if not pilot_path.exists() or not followup_path.exists():
        data.setdefault("validation_domains", {})["near_field"] = {"status": "NOT_STUDIED", "cases_tested": 0}
        return
    pilot, followup = read_json(pilot_path), read_json(followup_path)
    verify_artifacts(folder, read_json(folder/"validation.json")["artifact_sha256"])
    verify_artifacts(folder/"followup", followup["artifact_sha256"])
    pilot_cases = {r["case"]: r for r in pilot["cases"]}
    modes = {mode: {r["case"]: r for r in rows} for mode, rows in followup["modes"].items()}
    for mode, records in modes.items():
        for name, record in records.items():
            if read_json(folder/f"followup/{mode}/{name}-summary.json") != record:
                raise ValueError(f"Near-field summary differs from its checked artifact: {name}")
    if read_json(folder/"followup/native/cross-native.json") != followup["native_cross_framework"]:
        raise ValueError("Near-field cross-framework summary differs from its checked artifact")
    cross = {r["case"]: r for r in read_json(folder/"cross-framework.json")["cases"] if r["case"].startswith("A")}
    cross.update({r["case"]: r for r in followup["native_cross_framework"]["cases"]})
    for record in data["cases"]:
        name = record["case"]
        if name not in pilot_cases:
            continue
        initial = pilot_cases[name]
        mode = "li" if name == "B05" else "native"
        raw = modes[mode].get(name)
        spec = initial["definition"] if raw is None else raw["case_definition"]
        current_path = root/f"cases/{name[0]}/{name}/case.yaml"
        if spec != record["case_definition"] or (current_path.exists() and load_case(current_path) != spec):
            raise ValueError(f"Stale near-field case definition: {name}")
        if raw is not None:
            source = f"results/nearfield/followup/{mode}/{name}-summary.json"
            if read_json(root/source) != raw:
                raise ValueError(f"Near-field summary differs from its checked artifact: {name}")
            evidence = periodic(raw)
        else:
            source = "results/nearfield/study.json"
            final = initial["entries"][initial["final_entry"]]
            checks, worst = physical(initial["entries"])
            _, final_metrics = physical([final])
            reference = initial.get("planar_reference_field_errors") or {}
            checks["analytic_internal_fields"] = all(within(reference.get(k), 1e-8) for k in ("relative_E_all", "relative_H_all"))
            evidence = {"status": "PASS" if all(checks.values()) else "UNVERIFIED", "checks": checks,
                        "settings": final["settings"], "quadrature": {k: final[k] for k in ("field_grid", "z_nodes", "probe_grid")},
                        "final_metrics": final_metrics, "worst_checked_metrics": worst,
                        "planar_reference_field_errors": reference, "polarizations": final["polarizations"]}
        case = resolve(spec, "nominal", {}, SolverSettings(**evidence["settings"]))
        point = {"variant": "nominal", "wavelength_nm": case.wavelength, "theta_deg": case.theta, "phi_deg": case.phi}
        matched = []
        for i, p in enumerate(record["points"]):
            resolved = resolve(spec, p["variant"], p, SolverSettings(**evidence["settings"]))
            if p["variant"] == "nominal" and (resolved.wavelength, resolved.theta, resolved.phi) == (case.wavelength, case.theta, case.phi):
                matched.append(i)
        evidence.update(mode="1D Li + continuous-Dx reconstruction" if mode == "li" else "native Laurent",
                        solver="grcwa", scope="one nominal excitation; fixed interior probes and horizontal native interfaces",
                        point=point, far_field_point_indices=matched, source=source)
        if name in cross and mode == "native":
            comparison = cross[name]
            ok = all(within(comparison["errors"].get(k), 1e-6) for k in ("relative_E_all", "relative_H_all"))
            evidence["field_cross_framework"] = {"status": "PASS" if ok else "FAIL", "solvers": ["grcwa", "torcwa"], "errors": comparison["errors"]}
            if not ok:
                evidence["status"] = "UNVERIFIED"
        else:
            evidence["field_cross_framework"] = {"status": "NOT_TESTED", "reason": "No matched cross-framework reconstructed-field evidence"}
        if name == "B05":
            evidence["native_control"] = periodic(modes["native"][name])
        record["near_field"] = evidence
    tested = [r for r in data["cases"] if r["near_field"]["status"] != "NOT_STUDIED"]
    data.setdefault("validation_domains", {})["near_field"] = {
        "status": "PARTIAL_SCOPE", "cases_tested": len(tested), "cases_total": len(data["cases"]),
        "nominal_configurations_passed": sum(r["near_field"]["status"] == "PASS" for r in tested),
        "field_cross_framework_cases": sum(r["near_field"]["field_cross_framework"]["status"] == "PASS" for r in tested),
        "thresholds": THRESHOLDS, "coverage_unit": "case nominal excitation, not the full far-field sweep",
        "limitations": ["Meent, SPECTRA-RCWA and Lumerical near fields are not covered",
                        "Absorption checks validate per-layer integrals, not pointwise loss-density ground truth",
                        "Horizontal native interface algebra only; no certification of all lateral boundary traces",
                        "Fixed-probe global norms do not certify a maximum-norm local field error",
                        "B05 reconstructed fields have no matched cross-framework field comparison"],
        "evidence_sha256": {str(p.relative_to(root)): sha256(p.read_bytes()).hexdigest() for p in (pilot_path, followup_path)}}


def nearfield_table(records):
    from .tables import markdown_table, pretty

    rows = []
    for rec in records:
        evidence = rec.get("near_field", {"status": "NOT_STUDIED"})
        if evidence["status"] == "NOT_STUDIED":
            rows.append((rec["case"], "NOT_STUDIED", "—", "—", "—", "—", "—", "—"))
            continue
        metrics = evidence["final_metrics"]
        point = evidence["point"]
        excitation = f"{point['wavelength_nm']:g} nm / {point['theta_deg']:g}° / {point['phi_deg']:g}°"
        rows.append((rec["case"], evidence["status"]+" (nominal only)", excitation, evidence["mode"],
                     evidence["settings"]["order"], pretty(metrics["max_absorption_error"]),
                     pretty(metrics["max_horizontal_tangential_jump"]), evidence["field_cross_framework"]["status"]))
    return markdown_table(("Case", "Near-field status", "Wavelength / theta / phi", "grcwa mode", "Half-order", "Volume vs 1-R-T error",
                           "Horizontal Et/Ht relative jump", "grcwa/torcwa internal E/H"), rows)


def nearfield_conclusion(data):
    domain = data.get("validation_domains", {}).get("near_field", {})
    if not domain.get("cases_tested"):
        return "Near-field validation has not been studied in this dataset."
    return (f"Near-field evidence covers {domain['cases_tested']}/{domain['cases_total']} cases at one nominal excitation each; "
            f"{domain['nominal_configurations_passed']} selected configurations pass their stated criteria. "
            "B01/C01/C05 use native Laurent fields; B05 requires Li factorization and continuous-Dx reconstruction, "
            "while its native Laurent control remains unverified. Far-field agreement alone does not establish "
            "local field accuracy. These results do not certify all solvers, all sweep points or all material-boundary traces.")
