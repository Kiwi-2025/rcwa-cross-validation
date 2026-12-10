from dataclasses import replace

import numpy as np
import pytest
from threadpoolctl import threadpool_limits

from rcwa_cv.case_loader import catalog, load_case, resolve
from rcwa_cv.models import SolverSettings
from rcwa_cv.validation.nearfield import evaluate, planar_reference


@pytest.mark.parametrize("case_id,theta,phi", [("A02", 0, 0), ("A03", 22, 31), ("A04", 37, 19)])
def test_internal_fields_and_independent_volume_absorption(case_id, theta, phi):
    settings = SolverSettings(0, 32, 1)
    case = resolve(load_case(catalog(case_id)[0]), "nominal", {"theta_deg": theta, "phi_deg": phi}, settings)
    with threadpool_limits(limits=1):
        summary, fields, _ = evaluate(case, settings, field_grid=16, z_nodes=24)
        exact = planar_reference(case)
    assert np.allclose(fields, exact, atol=1e-9, rtol=1e-9)
    for pol in summary["polarizations"]:
        assert pol["absorption_error"] < 1e-9
        assert all(abs(layer["volume_flux_error"]) < 1e-9 for layer in pol["layers"])
        assert all(max(j["relative_Et_jump"], j["relative_Ht_jump"]) < 1e-9 for j in pol["interfaces"])


def test_volume_loss_is_not_copied_from_far_field():
    settings = SolverSettings(4, 128, 1)
    case = resolve(load_case(catalog("B05")[0]), "nominal", {}, settings)
    with threadpool_limits(limits=1):
        coarse, _, _ = evaluate(case, settings, field_grid=16, z_nodes=3)
        fine, _, _ = evaluate(case, settings, field_grid=128, z_nodes=24)
    assert any(abs(a["volume_absorption"]-b["volume_absorption"]) > 1e-5
               for a, b in zip(coarse["polarizations"], fine["polarizations"]))
    assert all(abs(a["far_absorption"]-b["far_absorption"]) < 1e-12
               for a, b in zip(coarse["polarizations"], fine["polarizations"]))


@pytest.mark.parametrize("case_id,theta,phi", [("A04", 31, 23), ("B03", 12, 27), ("C05", 0, 0)])
def test_gpu_internal_fields_match_cpu_at_physical_probes(case_id, theta, phi):
    torch = pytest.importorskip("torch")
    pytest.importorskip("torcwa")
    if not torch.cuda.is_available():
        pytest.skip("CUDA unavailable")
    from rcwa_cv.validation.nearfield_cross import fields

    settings = SolverSettings(2, 64, 1)
    spec = load_case(catalog(case_id)[0])
    case = resolve(spec, "nominal", {"theta_deg": theta, "phi_deg": phi}, settings)
    with threadpool_limits(limits=1):
        _, cpu, _ = evaluate(case, settings, field_grid=16, z_nodes=4)
        gpu, _ = fields(case, settings)
    assert np.allclose(cpu, gpu, atol=1e-7, rtol=1e-7)


@pytest.mark.parametrize("case_id,order", [("B05", 4), ("C01", 2)])
def test_fft_loss_quadrature_equals_explicit_spatial_sum(case_id, order):
    settings = SolverSettings(order, 64, 1)
    case = resolve(load_case(catalog(case_id)[0]), "nominal", {"theta_deg": 17, "phi_deg": 23}, settings)
    with threadpool_limits(limits=1):
        spatial, _, _ = evaluate(case, settings, field_grid=31, z_nodes=8)
        spectral, _, _ = evaluate(case, settings, field_grid=31, z_nodes=8, absorption_method="fft_quadrature")
    for left, right in zip(spatial["polarizations"], spectral["polarizations"], strict=True):
        assert abs(left["volume_absorption"]-right["volume_absorption"]) < 1e-12


def test_li_reconstructed_loss_and_native_far_field():
    from rcwa_cv.validation.nearfield_li import evaluate_li
    from rcwa_cv.solvers.grcwa_cpu import solve

    settings = SolverSettings(16, 512, 1)
    case = resolve(load_case(catalog("B05")[0]), "nominal", {}, settings)
    with threadpool_limits(limits=1):
        summary, _, _ = evaluate_li(case, settings, field_grid=512, z_nodes=64)
        exterior = solve(case, settings, li_factorization=True)
    for pol, row in enumerate(summary["polarizations"]):
        assert abs(row["R"]-exterior.totals[0, pol]) < 1e-10
        assert abs(row["T"]-exterior.totals[1, pol]) < 1e-10
        assert row["absorption_error"] < 1e-7
    assert summary["polarizations"][1]["raw_li_absorption_error"] > 1e-3


def test_followup_cache_tracks_physics_when_extending_orders():
    from rcwa_cv.validation.nearfield_followup import same_measurement

    identity = {"case_definition": {"id": "B05"}, "settings": {"order": 16}, "xy": 512,
                "nz": 64, "code_sha256": {"nearfield.py": "evaluator", "nearfield_followup.py": "runner"}}
    extended = {**identity, "plan": {"orders": [16, 24, 32]}}
    assert same_measurement(identity, extended)
    assert not same_measurement(identity, {**extended, "settings": {"order": 24}})
    assert not same_measurement(identity, {**extended, "code_sha256": {"nearfield.py": "different"}})


def test_scattering_cache_preserves_fields_and_restores_native_function():
    import grcwa.rcwa as native
    from rcwa_cv.validation.nearfield_cache import scattering_cache

    settings = SolverSettings(2, 64, 1)
    case = resolve(load_case(catalog("C05")[0]), "nominal", {}, settings)
    original = native.GetSMatrix
    with threadpool_limits(limits=1):
        plain, a, _ = evaluate(case, settings, field_grid=16, z_nodes=4)
        with scattering_cache():
            cached, b, _ = evaluate(case, settings, field_grid=16, z_nodes=4)
        assert native.GetSMatrix is original
    assert np.allclose(a, b, atol=1e-12, rtol=1e-12)
    for left, right in zip(plain["polarizations"], cached["polarizations"], strict=True):
        assert abs(left["R"]-right["R"]) < 1e-12
        assert abs(left["T"]-right["T"]) < 1e-12
