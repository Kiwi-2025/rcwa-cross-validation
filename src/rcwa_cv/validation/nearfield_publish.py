from pathlib import Path
import json
import shutil
import hashlib
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
import platform
from importlib.metadata import version

from ..case_loader import ROOT

def publish(native_cache=None, li_cache=None):
    root = ROOT
    destination = root/'results/nearfield/followup'
    sources = {'native': native_cache or root/'.runs/nearfield-followup', 'li': li_cache or root/'.runs/nearfield-li'}
    destination.mkdir(parents=True, exist_ok=True)
    summary = {'created_utc': datetime.now(timezone.utc).isoformat(), 'host': platform.platform(), 'modes': {}}
    for mode, folder in sources.items():
        target = destination/mode
        target.mkdir(exist_ok=True)
        records = []
        for path in sorted(folder.glob('*-summary.json')):
            record = json.loads(path.read_text())
            if record['status'] == 'RUNNING':
                raise RuntimeError(f'Study not finished: {path}')
            records.append(record)
        if len(records) != (4 if mode == 'native' else 1):
            raise RuntimeError(f'Incomplete case coverage for {mode}')
        for path in sorted(folder.glob('*.json')):
            shutil.copy2(path, target/path.name)
        for path in sorted(folder.glob('*.npz')):
            shutil.copy2(path, target/path.name)
        summary['modes'][mode] = records
    native_by_case = {r['case']: r for r in summary['modes']['native']}
    li_by_case = {r['case']: r for r in summary['modes']['li']}
    selected = {name: native_by_case[name] for name in ('B01', 'C01', 'C05')}
    selected['B05'] = li_by_case['B05']
    summary['selected_case_modes'] = {name: {'mode': 'li' if name == 'B05' else 'native',
                                           'status': r['status'], 'settings': r['final_settings']}
                                      for name, r in selected.items()}
    test_path = root/'.runs/nearfield-followup-tests.xml'
    if test_path.exists():
        suites = list(ET.parse(test_path).getroot().iter('testsuite'))
        summary['tests'] = {key: sum(int(s.get(key, 0)) for s in suites) for key in ('tests', 'failures', 'errors', 'skipped')}
    else:
        summary['tests'] = {'status': 'NOT_RUN'}
    summary['software'] = {name: version(name) for name in ('grcwa', 'numpy', 'scipy', 'rcwa-cross-validation')}
    cross = json.loads((sources['native']/'cross-native.json').read_text())
    if len(cross['cases']) != 3 or any(row['status'] != 'PASS' for row in cross['cases']):
        raise RuntimeError('Final native cross-framework checks are incomplete or failing')
    summary['native_cross_framework'] = cross
    summary['source_sha256'] = {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (root/'src/rcwa_cv/validation/nearfield.py',
                                          root/'src/rcwa_cv/validation/nearfield_followup.py',
                                          root/'src/rcwa_cv/validation/nearfield_li.py', root/'src/rcwa_cv/validation/nearfield_cache.py',
                                          root/'src/rcwa_cv/validation/nearfield_followup_cross.py', root/'src/rcwa_cv/validation/nearfield_cross.py',
                                          root/'tests/test_nearfield.py', Path(__file__))}
    (destination/'summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    lines = ['# Higher-order near-field follow-up', '',
             f"Under the stated fixed-probe criteria, {sum(r['status'] == 'PASS' for r in selected.values())}/4 selected case/mode combinations pass: "
             'native Laurent for B01/C01/C05 and Li/continuous-Dx reconstruction for B05. '
             f"The native B05 control remains {native_by_case['B05']['status']}.", '',
             'Nominal points and the original fixed physical probes are retained. Thresholds remain 1% in global E/H changes, '
             '1e-3 in volume/flux absorption balance, 2.5e-4 in absorption refinement and 1e-7 in horizontal native tangential residuals. '
             'Two successive Fourier refinements must pass. Physical checks cover the final three orders and independent material/xy/z refinements.', '',
             '| Case | Mode | Final half-order | Last relative E change | Last relative H change | Max absorption error | Status |',
             '| --- | --- | --- | --- | --- | --- | --- |']
    for mode, records in summary['modes'].items():
        for rec in records:
            last = rec['order_steps'][-1]
            change = last.get('field_change', {})
            error = max(p['absorption_error'] for p in last['measurement']['polarizations'])
            lines.append(f"| {rec['case']} | {mode} | {rec['final_settings']['order']} | {change.get('relative_E_all', 0):.3g} | {change.get('relative_H_all', 0):.3g} | {error:.3g} | {rec['status']} |")
    lines += ['', '![Higher-order field changes](convergence.png)', '', 'The original [pilot](../README.md) remains unchanged. Native means the direct Fourier/Laurent reconstruction. '
              'The Li mode uses the 1D inverse rule and reconstructs Ex from continuous Dx divided by the physical permittivity '
              '[following Weismann et al.](https://arxiv.org/abs/1507.06364). It is a different numerical mode; '
              'a successful Li result does not certify the unresolved native Laurent mode. Horizontal boundary residuals '
              'test the native Fourier solution, not corrected point traces at interface corners.', '',
              'The FFT absorption quadrature is algebraically equivalent to the explicit spatial midpoint sum. '
              'It samples the physical local loss independently of the solver material convolution. '
              'See `summary.json` for per-polarization/per-layer balance, bulk and boundary-band changes, settings, tests and provenance. '
              'Each mode directory contains every saved field measurement for reproduction.', '',
              'The final native settings of B01, C01 and C05 are also checked against torcwa GPU internal fields '
              'at the same physical probes, with a relative tolerance of 1e-6. See `native/cross-native.json`. '
              'This GPU check does not cover the separate B05 Li reconstruction mode.']
    (destination/'README.md').write_text('\n'.join(lines)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout='constrained')
    for mode, records in summary['modes'].items():
        for rec in records:
            steps = [s for s in rec['order_steps'] if 'field_change' in s]
            axis = axes[0 if rec['case'].startswith('B') else 1]
            axis.plot([s['order'] for s in steps],
                      [max(s['field_change']['relative_E_all'], s['field_change']['relative_H_all']) for s in steps],
                      'o-', label=rec['case']+' '+mode)
    for axis, title in zip(axes, ('One-dimensional gratings', 'Two-dimensional structures')):
        axis.axhline(.01, color='gray', ls='--', label='Unchanged 1% criterion')
        axis.set(xlabel='Fine Fourier half-order', ylabel='Relative change of internal E/H', yscale='log', title=title)
        axis.legend(fontsize=8)
    fig.savefig(destination/'convergence.png', dpi=160)
    plt.close(fig)
    summary['artifact_sha256'] = {str(p.relative_to(destination)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sorted(destination.rglob('*')) if p.is_file() and p != destination/'summary.json'}
    (destination/'summary.json').write_text(json.dumps(summary, indent=2)+'\n')
    print([(mode, [(r['case'], r['status'], r['final_settings']['order']) for r in records]) for mode, records in summary['modes'].items()])


def main():
    publish()


if __name__ == '__main__':
    main()
