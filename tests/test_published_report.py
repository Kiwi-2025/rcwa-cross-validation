"""Check the published documentation without launching optical solvers."""
import re

from rcwa_cv.case_loader import ROOT
from rcwa_cv.reporting.benchmark import DATASET, appendix_text, report_text
from rcwa_cv.storage import read_json


def test_report_matches_saved_evidence_and_includes_all_charts():
    data = read_json(DATASET)
    report = report_text(data)
    assert report == (ROOT / "BENCHMARK_REPORT.md").read_text(encoding="utf-8")
    assert appendix_text(data) == (ROOT / "TECHNICAL_APPENDIX.md").read_text(encoding="utf-8")
    assert re.findall(r"^## (.+)$", report, re.M) == [
        "1 Computational cases", "2 Far-field results", "3 Rayleigh observations", "4 Convergence analysis"]
    for case in data["cases"]:
        cid = case["case"]
        for title, folder in [("Far", "published"), ("Cutoff", "rayleigh")]:
            header = f"### {title} {cid}\n"
            if title == "Cutoff" and cid.startswith("A"):
                assert header not in report
                continue
            section = report.split(header)[1].split("\n##")[0]
            for pol in "sp":
                path = f"results/rayleigh_cpu/{folder}/{cid}_{pol}.png"
                assert f"]({path})" in section
                assert (ROOT / path).is_file()
    assert report.count("| Cutoff (nm)") == 12
    assert len(re.findall(r"^\| [0-9.]+ \| [RT]\(", report, re.M)) == 44
