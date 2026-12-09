"""SPECTRA-RCWA integration checks. Added but not executed during integration."""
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
