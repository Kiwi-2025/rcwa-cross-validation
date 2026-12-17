"""Input generation and synthetic channel tests only."""
import json

import numpy as np

from rcwa_cv.conventions import result_from_amplitudes, wavevectors
from rcwa_cv.models import SolverSettings
from rcwa_cv.validation import rayleigh


SETTINGS = SolverSettings(8, 128, 1)


def test_cutoff_pairs_and_return_directions():
    points = list(rayleigh.sweep(SETTINGS))
    assert len(points) == 24
    assert {p["cutoff_nm"] for p, _ in points} == {750, 1000, 1500}
    for point, jobs in points:
        forward = jobs["forward"]
        assert jobs["reverse_T0"].incident == forward.exit
        if point["offset_nm"] > 0:
            assert "reverse_order" not in jobs
            continue
        reverse = jobs["reverse_order"]
        assert reverse.incident == (forward.exit if point["port"] else forward.incident)
        k, _ = wavevectors(reverse, np.array([[point["order"], 0]]))
        np.testing.assert_allclose(k, 0, atol=1e-12)


def test_export(tmp_path):
    rayleigh.prepare(tmp_path, SETTINGS)
    assert len(list(tmp_path.glob("*.lsf"))) == 60
    plan = json.loads((tmp_path / "plan.json").read_text())
    path = plan["points"][0]["jobs"]["reverse_order"]["script"]
    script = (tmp_path / path).read_text()
    assert 'set("max number ku",8);' in script
    assert 'set("index",1.5);' in script.split("addrect;")[1]
    assert "balance_s=totals.Rs+totals.Ts-1;" in script
    assert "balance_p=totals.Rp+totals.Tp-1;" in script
    assert path.replace(".lsf", ".mat") in script


def test_synthetic_imbalance_and_reciprocal_order():
    point, jobs = next(rayleigh.sweep(SETTINGS))
    orders = np.array([[m, 0] for m in range(-2, 3)])
    group = {}
    for name, case in jobs.items():
        amp = np.zeros((2, 5, 2, 2), complex)
        amp[1, 2] = np.eye(2)
        group[name] = result_from_amplitudes(case, orders, amp, {})
    group["forward"].power[1, 0] = [.2, .3]
    group["forward"].totals[1] += [.2, .3]
    group["reverse_order"].power[1, 0] = [.1, .3]
    report = rayleigh.diagnose(point, group)
    np.testing.assert_allclose(report["energy"]["forward"]["balance"], [.2, .3])
    np.testing.assert_allclose(report["reciprocity_abs"]["reverse_order"], [.1, 0])
    assert report["reciprocity_abs"]["reverse_T0"] == [0, 0]


def test_partial_failure_keeps_forward(monkeypatch, tmp_path):
    from contextlib import nullcontext
    import pytest

    point, jobs = next(rayleigh.sweep(SETTINGS))

    def synthetic(case, settings, **kwargs):
        if case.theta and kwargs.get("match_fourier_order"):
            raise ValueError("grazing")
        orders = np.array([[m, 0] for m in range(-2, 3)])
        return result_from_amplitudes(case, orders, np.zeros((2, 5, 2, 2)), {})

    monkeypatch.setattr(rayleigh, "sweep", lambda _: [(point, jobs)])
    monkeypatch.setattr(rayleigh.lumerical, "session", nullcontext)
    monkeypatch.setattr(rayleigh.lumerical, "solve", synthetic)
    monkeypatch.setattr(rayleigh.spectra_rcwa, "solve", synthetic)
    with pytest.raises(SystemExit, match="1 solver/point"):
        rayleigh.run(tmp_path, SETTINGS)
    data = json.loads(next(tmp_path.glob("*results.json")).read_text())
    assert "grazing" in data["lumerical"]["errors"]["reverse_order"]
    assert "reverse_order" not in data["differences"]
    assert data["differences"]["forward"]["complete"]
