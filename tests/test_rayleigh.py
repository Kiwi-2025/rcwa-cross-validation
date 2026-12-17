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

    point, jobs = next(rayleigh.sweep(SETTINGS))

    def synthetic(case, settings, **kwargs):
        if case.theta and kwargs.get("match_fourier_order"):
            raise ValueError("grazing")
        orders = np.array([[m, 0] for m in range(-2, 3)])
        return result_from_amplitudes(case, orders, np.zeros((2, 5, 2, 2)), {})

    monkeypatch.setattr(rayleigh, "sweep", lambda *_: [(point, jobs)])
    monkeypatch.setattr(rayleigh.lumerical, "session", nullcontext)
    monkeypatch.setattr(rayleigh.lumerical, "solve", synthetic)
    monkeypatch.setattr(rayleigh.spectra_rcwa, "solve", synthetic)
    assert rayleigh.run(tmp_path, SETTINGS) == 1
    data = json.loads(next(tmp_path.glob("*results.json")).read_text())
    assert "grazing" in data["lumerical"]["errors"]["reverse_order"]
    assert "reverse_order" not in data["differences"]
    assert data["differences"]["forward"]["complete"]


def test_periodic_suite():
    from dataclasses import replace

    counts = {}
    total = 0
    for case_id in rayleigh.CASES:
        points = list(rayleigh.sweep(SETTINGS, case_id))
        counts[case_id] = len(points)
        for point, jobs in points:
            total += len(jobs)
            case = jobs["forward"]
            assert ("reverse_T0" in jobs) == (case_id in {"B01", "B02", "B04"})
            assert point["lossy"] == (case_id in {"B05", "C01"})
            assert case.wavelength == point["cutoff_nm"] + point["offset_nm"]
            at_root = replace(case, wavelength=point["cutoff_nm"])
            channels = point["channels"]
            for c in channels:
                _, kz2 = wavevectors(at_root, np.array([[c["m"], c["n"]]]))
                assert abs(kz2[c["port"], 0]) < 1e-10
                assert (c["kz_squared"] > 0) == (point["offset_nm"] < 0)
            if case_id == "B03":
                assert len(channels) == 1
            if case_id == "B06":
                assert {c["port"] for c in channels} == {0, 1}
            if case_id == "B05":
                assert not point["within_original_band"]
    assert list(counts.values()) == [24, 24, 48, 24, 24, 32, 32, 16, 32, 32, 32, 32]
    assert total == 460


def test_2d_degeneracy_and_absorption(tmp_path):
    from rcwa_cv.geometry import rectangular_orders

    for case_id, count in [("C01", 4), ("C02", 8)]:
        point, jobs = next(rayleigh.sweep(SETTINGS, case_id))
        case = jobs["forward"]
        orders = rectangular_orders(case, SETTINGS)
        amp = np.zeros((2, len(orders), 2, 2), complex)
        result = result_from_amplitudes(case, orders, amp, {})
        result.totals[1] = [.8, .9]
        report = rayleigh.diagnose(point, {"forward": result})
        assert len(report["threshold_power"]) == count
        assert "R(-1,1)" in report["threshold_power"]
        energy = report["energy"]["forward"]
        if case_id == "C01":
            np.testing.assert_allclose(energy["absorption"], [.2, .1])
            assert energy["conservation_or_passivity_error"] == 0
            script = rayleigh.lumerical.diagnostic_script(case, SETTINGS, tmp_path / "out.mat")
            assert "absorption_s=1-(totals.Rs+totals.Ts);" in script
            assert 'set("max number kv",8);' in script
        else:
            assert "T(-1,1)" in report["threshold_power"]
            np.testing.assert_allclose(energy["balance"], [-.2, -.1])


def test_geometry_variants():
    settings = SolverSettings(4, 128, 16)
    def jobs(case_id):
        return next(rayleigh.sweep(settings, case_id))[1]

    trapezoid = jobs("B04")
    assert len(trapezoid["forward"].layers) == 16
    assert trapezoid["reverse_T0"].layers == trapezoid["forward"].layers[::-1]
    assert jobs("C04")["forward"].layers[0].shapes[0].rotation == 45
    assert jobs("C05")["forward"].layers[0].shapes[0].center == (175, 0)
