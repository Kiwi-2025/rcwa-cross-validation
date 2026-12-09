"""SPECTRA-RCWA conventions, material operators and publication checks."""
from dataclasses import replace

import numpy as np
import pytest

from rcwa_cv.case_loader import catalog, load_case, resolve
from rcwa_cv.models import SolverSettings
from rcwa_cv.references import multilayer
from rcwa_cv.reporting.benchmark import case_status, case_table, compare_certified, optical_data
from rcwa_cv.solvers import MODULES, adapter
from rcwa_cv.validation.compare import differences, meets
from rcwa_cv.validation.physics import checks


@pytest.fixture
def spectra_cpu(monkeypatch):
    pytest.importorskip("torch")
    pytest.importorskip("spectra_rcwa")
    monkeypatch.setenv("RCWA_SPECTRA_DEVICE", "cpu")
    return adapter("spectra")


@pytest.mark.parametrize("case_id,variant,theta,phi", [
    ("A01", "nominal", 30, 37), ("A01", "reverse", 55, 37),
    ("A02", "nominal", 0, 37), ("A03", "nominal", 23, 0), ("A04", "nominal", 0, 0),
])
def test_spectra_planar_conventions(spectra_cpu, case_id, variant, theta, phi):
    settings = SolverSettings(0, 2, 1)
    spec = load_case(catalog(case_id)[0])
    point = {**spec["variants"].get(variant, {}), "theta_deg": theta, "phi_deg": phi}
    case = resolve(spec, variant, point, settings)
    result = spectra_cpu.solve(case, settings)
    assert meets(differences(result, multilayer.solve(case, settings)), 1e-8)
    assert max(checks(result, case.lossy).values()) <= 1e-8
    assert result.metadata["rayleigh_nudge"] == 0
    assert result.metadata["precision"] == "complex128"


@pytest.mark.parametrize("case_id,settings", [
    ("B03", SolverSettings(4, 128, 1)),  # conical incidence
    ("B06", SolverSettings(4, 128, 1)),  # many permittivity values, thick layer
    ("C05", SolverSettings(2, 64, 1)),   # patterned layers and a uniform spacer
    ("C06", SolverSettings(2, 64, 1, 1)),  # unequal transverse Fourier bounds
])
def test_spectra_matches_same_laurent_operator(spectra_cpu, case_id, settings):
    case = resolve(load_case(catalog(case_id)[0]), "nominal", {}, settings)
    result = spectra_cpu.solve(case, settings)
    reference = adapter("grcwa").solve(case, settings)
    assert meets(differences(result, reference), 1e-7)


def test_spectra_translation_preserves_power_and_changes_phase(spectra_cpu):
    settings = SolverSettings(4, 128, 1)
    case = resolve(load_case(catalog("B01")[0]), "nominal", {}, settings)
    layer, = case.layers
    shape, = layer.shapes
    shifted = replace(case, layers=(replace(layer, shapes=(
        replace(shape, center=(shape.center[0] + case.period[0] / 4, shape.center[1])),)),))
    first, second = spectra_cpu.solve(case, settings), spectra_cpu.solve(shifted, settings)
    phase = np.exp(-0.5j * np.pi * first.orders[:, 0])[None, :, None, None]
    assert np.allclose(first.power, second.power, atol=1e-8)
    assert np.allclose(second.amplitude, first.amplitude * phase, atol=1e-8)


@pytest.mark.parametrize("case_id", ["B02", "B05"])
def test_spectra_li_operator(spectra_cpu, case_id):
    settings = SolverSettings(24, 1024, 1)
    case = resolve(load_case(catalog(case_id)[0]), "nominal", {"wavelength_nm": 1200}, settings)
    reference = adapter("grcwa").solve(case, settings, li_factorization=True)
    result = spectra_cpu.solve(case, settings, li_factorization=True)
    assert result.metadata["numerical_mode"] == "1D Li inverse rule"
    assert meets(differences(result, reference), 1e-7)


@pytest.mark.parametrize("case_id", ["B01", "B04", "B06"])
def test_spectra_refinement_grid_supports_every_order(case_id):
    from rcwa_cv.validation.class_b import refinement_plan

    plan = refinement_plan(case_id, "spectra")
    assert len(plan["grid"]) >= 2
    assert min(plan["grid"]) >= 4 * max(plan["order"]) + 1


def test_spectra_publication_preserves_history_and_rejects_mismatches(tmp_path):
    from copy import deepcopy
    from rcwa_cv.case_loader import points
    from rcwa_cv.storage import read_json, write_json
    from rcwa_cv.validation.spectra_publish import merge_spectra

    spec = load_case(catalog("A02")[0])
    canonical = [{"variant": variant, **point} for variant, point in points(spec, "quick")]
    data = {"cases": [{"case": "A02", "case_definition": spec, "points": canonical,
                       "solvers": {"lumerical": [{"historical": True}]}}]}
    original = deepcopy(data)
    write_json(tmp_path / "case-definitions/A02.json", spec)
    for i, point in enumerate(canonical):
        write_json(tmp_path / f"spectra/A02/{i:02d}.json", {
            "variant": point["variant"], "point": {k: v for k, v in point.items() if k != "variant"},
            "software": {"version": "1.6.2", "device": "cuda:0", "precision": "complex128"}})
    merged = merge_spectra(data, tmp_path)
    assert data == original
    assert merged["cases"][0]["solvers"]["lumerical"] == original["cases"][0]["solvers"]["lumerical"]
    path = tmp_path / "spectra/A02/00.json"
    saved = read_json(path)
    for modified in (dict(saved, variant="wrong"),
                     dict(saved, software={**saved["software"], "device": "cpu"}),
                     dict(saved, software={**saved["software"], "version": "different"})):
        write_json(path, modified)
        with pytest.raises(ValueError):
            merge_spectra(data, tmp_path)
        assert data == original


def test_pending_spectra_keeps_historical_joint_evidence():
    settings = SolverSettings(0, 2, 1)
    case = resolve(load_case(catalog("A02")[0]), "nominal", {}, settings)
    full = {"power_converged": True, "full_converged": True,
            "sample": optical_data(multilayer.solve(case, settings))}
    record = {"case": "C02", "joint_convergence": True, "solvers": {
        name: [full] for name in MODULES if name != "spectra"}}
    pairs = compare_certified(record)
    assert "spectra" not in pairs
    assert all(rows[0]["full_pass"] for rows in pairs.values())
    assert case_status(pairs, 1) == "Pass"
    assert "待测试 / Pending testing" in case_table(pairs, 1, record)
    record["solvers"]["spectra"] = [{"power_converged": False, "full_converged": False}]
    assert not any(compare_certified(record).values())
    record["solvers"]["spectra"] = [full]
    assert len(compare_certified(record)) == 4
    assert all(rows[0]["full_pass"] for rows in compare_certified(record).values())


def test_pending_notebook_sweep_needs_no_runtime():
    from rcwa_cv.notebook import solve_sweep

    assert solve_sweep("spectra", {}, {"comparisons": {}}) == {}
