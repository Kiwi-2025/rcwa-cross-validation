"""Unified benchmark entry point for far-field and near-field validation domains."""
from threadpoolctl import threadpool_limits

from ..case_loader import ROOT
from ..reporting.benchmark import refresh_published_report


def run_nearfield(cache):
    import torch
    from .nearfield import run as pilot
    from .nearfield_cross import run as pilot_cross
    from .nearfield_followup import run as followup
    from .nearfield_followup_cross import run as final_cross
    from .nearfield_publish import publish

    torch.set_num_threads(2)
    with threadpool_limits(limits=1):
        pilot(["A02", "A04", "B01", "B05", "C01", "C05"], ROOT/"results/nearfield")
        for case in ("B01", "B05", "C01", "C05"):
            followup(case, cache/"nearfield-followup")
        followup("B05", cache/"nearfield-li", li=True)
    with threadpool_limits(limits=2):
        pilot_cross(ROOT/"results/nearfield")
        final_cross(cache/"nearfield-followup")
    # The unified domain adapter checks the raw evidence artifacts as well.
    # Refresh the pilot artifact manifest after a fresh run, not after a replay.
    from hashlib import sha256
    from ..storage import read_json, write_json
    folder = ROOT/"results/nearfield"
    manifest_path = folder/"validation.json"
    previous = read_json(manifest_path) if manifest_path.exists() else {}
    manifest = {"origin": "unified benchmark near-field run", "host": __import__('platform').platform(),
                "artifact_sha256": {p.name: sha256(p.read_bytes()).hexdigest()
                                    for p in sorted(folder.iterdir()) if p.is_file() and p != manifest_path},
                "previous_validation": {k: v for k, v in previous.items() if k not in ("artifact_sha256", "previous_validation")}}
    write_json(manifest_path, manifest)
    publish(native_cache=cache/"nearfield-followup", li_cache=cache/"nearfield-li")


def run_benchmark(cache, *, domain="all", fresh_b=False, reuse_published=False, nearfield_cache=None):
    if domain not in ("all", "far-field", "near-field"):
        raise ValueError("Unknown benchmark validation domain")
    if reuse_published:
        if fresh_b:
            raise ValueError("--fresh-b cannot be combined with --reuse-published")
        refresh_published_report()
        return
    if domain in ("all", "near-field"):
        run_nearfield(nearfield_cache or ROOT/".runs")
    if domain in ("all", "far-field"):
        from .study import run_benchmark as farfield
        farfield(cache, fresh_b=fresh_b)
    refresh_published_report()
