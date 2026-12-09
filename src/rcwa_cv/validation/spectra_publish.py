"""Add a completed SPECTRA CUDA study to the existing Lumerical benchmark."""
from argparse import ArgumentParser
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import platform

from ..case_loader import catalog, load_case, points
from ..reporting.benchmark import DATASET, refresh_published_report
from ..storage import read_json
from .b_followup import CASES, apply
from .study import version_signature


def merge_spectra(data, cache, followup_cache=None):
    """Preserve the historical cohort and validate every new point before merging."""
    merged = deepcopy(data)
    signatures = set()
    for record in merged["cases"]:
        case_id = record["case"]
        spec = load_case(catalog(case_id)[0])
        source = cache / "class-c" if case_id.startswith("C") else cache
        if (record["case_definition"] != spec
                or read_json(source / "case-definitions" / f"{case_id}.json") != spec):
            raise ValueError(f"Case definition differs for {case_id}.")
        expected = [{"variant": variant, **point} for variant, point in points(spec, "quick")]
        if record["points"] != expected:
            raise ValueError(f"Published excitation differs for {case_id}.")
        rows = [read_json(source / "spectra" / case_id / f"{i:02d}.json") for i in range(len(expected))]
        for row, point in zip(rows, expected, strict=True):
            if {"variant": row["variant"], **row["point"]} != point:
                raise ValueError(f"SPECTRA excitation differs for {case_id}.")
            software = row["software"]
            if not software["device"].startswith("cuda:") or software["precision"] != "complex128":
                raise ValueError("Publication requires actual complex128 CUDA evidence.")
            signatures.add(version_signature(software))
        record["solvers"]["spectra"] = rows
    if len(signatures) != 1:
        raise ValueError("SPECTRA evidence uses mixed software versions.")
    if followup_cache is not None:
        apply(merged, followup_cache, CASES)
    for record in merged["cases"]:
        for row in record["solvers"]["spectra"]:
            software = row["software"]
            if (not software["device"].startswith("cuda:") or software["precision"] != "complex128"
                    or version_signature(software) not in signatures):
                raise ValueError("Follow-up evidence differs from the SPECTRA CUDA cohort.")
    return merged


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--followup-cache", type=Path)
    args = parser.parse_args()
    data = merge_spectra(read_json(DATASET), args.cache, args.followup_cache)
    software = data["cases"][0]["solvers"]["spectra"][0]["software"]
    provenance = {"published_utc": datetime.now(timezone.utc).isoformat(),
                  "python": platform.python_version(), "platform": platform.platform(), **software}
    data.setdefault("validation_runs", {})["spectra"] = provenance
    data["software"].update({"SPECTRA-RCWA": software["version"],
                             "SPECTRA Python": provenance["python"],
                             "SPECTRA torch": software["torch"],
                             "SPECTRA CUDA runtime": software["cuda"],
                             "SPECTRA GPU": software["gpu"],
                             "SPECTRA OS": provenance["platform"]})
    refresh_published_report(data)


if __name__ == "__main__":
    main()
