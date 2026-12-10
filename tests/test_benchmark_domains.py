from copy import deepcopy
from hashlib import sha256

import pytest

from rcwa_cv.case_loader import ROOT
from rcwa_cv.reporting.benchmark import DATASET
from rcwa_cv.reporting.nearfield import attach_nearfield, periodic, physical, verify_artifacts
from rcwa_cv.storage import read_json


def test_unified_nearfield_coverage_preserves_farfield_samples():
    data = read_json(DATASET)
    original = deepcopy([r['solvers'] for r in data['cases']])
    attach_nearfield(data)
    assert [r['solvers'] for r in data['cases']] == original
    cases = {r['case']: r['near_field'] for r in data['cases']}
    assert sum(r['status'] == 'PASS' for r in cases.values()) == 6
    assert sum(r['status'] == 'NOT_STUDIED' for r in cases.values()) == 10
    assert cases['B05']['native_control']['status'] == 'UNVERIFIED'
    assert cases['B05']['field_cross_framework']['status'] == 'NOT_TESTED'
    assert cases['B05']['far_field_point_indices'] == []
    assert data['validation_domains']['near_field']['field_cross_framework_cases'] == 5
    assert data['validation_domains']['near_field']['status'] == 'PARTIAL_SCOPE'


def test_nearfield_status_is_derived_from_measurements_not_a_pass_label():
    record = read_json(ROOT/'results/nearfield/followup/li/B05-summary.json')
    assert periodic(record)['status'] == 'PASS'
    record['order_steps'][-1]['field_change']['relative_E_all'] = .02
    assert record['status'] == 'PASS'
    assert periodic(record)['status'] == 'UNVERIFIED'


def test_nonfinite_second_polarization_cannot_hide_behind_maximum():
    record = read_json(ROOT/'results/nearfield/followup/li/B05-summary.json')
    sample = record['order_steps'][-1]['measurement']
    sample['polarizations'][1]['absorption_error'] = float('nan')
    checks, _ = physical([sample])
    assert not checks['absorption']


def test_changed_case_definition_cannot_reuse_nearfield_evidence():
    data = read_json(DATASET)
    next(r for r in data['cases'] if r['case'] == 'C01')['case_definition']['wavelength_nm'] += 1
    with pytest.raises(ValueError, match='Stale near-field case definition'):
        attach_nearfield(data)


def test_missing_nearfield_files_are_not_promoted_to_pass(tmp_path):
    data = read_json(DATASET)
    attach_nearfield(data, root=tmp_path)
    assert all(r['near_field']['status'] == 'NOT_STUDIED' for r in data['cases'])


def test_evidence_tampering_is_rejected(tmp_path):
    path = tmp_path/'field.npz'
    path.write_bytes(b'original field evidence')
    hashes = {'field.npz': sha256(path.read_bytes()).hexdigest()}
    verify_artifacts(tmp_path, hashes)
    path.write_bytes(b'changed field evidence')
    with pytest.raises(ValueError, match='hash mismatch'):
        verify_artifacts(tmp_path, hashes)
