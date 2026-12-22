"""Build the reading report from the published far-field and Rayleigh records."""
import csv
from collections import defaultdict

from ..case_loader import ROOT
from ..storage import read_json
from .tables import markdown_table as table, pretty

BASE = "results/rayleigh_cpu"
NAV = ("[1 Cases](#1-computational-cases) · [2 Far field](#2-far-field-results) · "
       "[3 Rayleigh anomalies](#3-rayleigh-observations) · [4 Convergence](#4-convergence-analysis)")
GROUPS = {"A": "Planar stacks", "B": "One-dimensional gratings", "C": "Two-dimensional arrays"}
OBSERVATIONS = {
    "A01": "Forward p reflection vanishes near 56.31°. In reverse, both polarizations reach total reflection at the sampled angles from 45° upward.",
    "A02": "The coating suppresses reflection at the 550 nm design wavelength for both polarizations.",
    "A03": "Reflectance peaks at the 1550 nm design point among the sampled wavelengths and falls below 50% at 2000 nm.",
    "A04": "Reflectance decreases across the sampled wavelengths. The balance 1 − R − T measures absorption in the metal.",
    "B01": "At 1580 nm only the zero order propagates. The strong s and p split there persists after higher orders have closed.",
    "B02": "The grating reflects nearly all incident p power at 1650 nm. The shorter wavelengths in Chapter 3 probe a different diffraction regime.",
    "B03": "The conical setup mixes polarizations. The complex-amplitude comparison checks individual channels that total R and T combine.",
    "B04": "Both polarizations reflect less than 2% at all sampled points. The slice checks in Chapter 4 isolate sensitivity to the sloped sidewalls.",
    "B05": "The wires reflect over 96% of s power throughout the sweep. For p incidence, reflection stays below 12%.",
    "B06": "Reflection remains below 0.01% across the angular sweep. Inspect the transmitted orders to see how the grating redistributes power.",
    "C01": "The two polarizations have equal total reflectance to the displayed precision. Absorption accounts for the gap between R + T and unity.",
    "C02": "Reflectance rises with normalized frequency across the three sampled points. The cutoff sweep extends beyond this range.",
    "C03": "Increasing the pillar radius from 50 to 60 nm lowers reflectance for both input polarizations.",
    "C04": "A 90° rotation exchanges the s and p reflectances. At 45° their totals coincide.",
    "C05": "At each sampled wavelength the lateral shifts change total reflectance by less than 0.02 percentage points.",
    "C06": "Both wavelengths admit first transmitted orders in air-to-glass illumination. Compare signed orders before interpreting the similar totals.",
}


def charts(cid, source):
    return "\n\n".join(f"![{cid} {source} {pol} polarization, reflectance and transmittance]"
                       f"({BASE}/{source}/{cid}_{pol}.png)" for pol in "sp")


def case_intro(record):
    cid = record["case"]
    spec = record["case_definition"]
    period = " × ".join(map(str, spec["period_nm"][:spec["periodic_dimensions"]]))
    axis, scan = next(iter(spec["scan"].items()))
    unit = {"theta_deg": "Incidence angle (°)", "wavelength_nm": "Wavelength (nm)",
            "normalized_frequency": "Period / wavelength", "radius_nm": "Radius (nm)",
            "rotation_deg": "Rotation (°)"}[axis]
    return (f"[{cid}](cases/{cid[0]}/{cid}/{cid}.ipynb) · {spec['title']}",
            f"{period} nm" if period else "Uniform", f"{unit} {scan['start']}–{scan['stop']}",
            spec["description"], f"[Far field](#far-{cid.lower()})" +
            (f" · [Cutoff](#cutoff-{cid.lower()})" if period else ""))


def far_section(rec):
    cid = rec["case"]
    pairs = [r for rows in rec["comparisons"].values() for r in rows]
    points = rec["solvers"]["lumerical"]
    ranges = []
    for pol, i in zip("sp", range(2)):
        values = [100 * p["sample"]["R"]["total"][i] for p in points]
        ranges.append(f"{pol} {min(values):z.4f}–{max(values):z.4f}%")
    def peak(key):
        return pretty(max((x[key] for x in pairs if x.get(key) is not None), default=None))
    return [f"### Far {cid}", f"**{rec['title']}** · {len(points)} points · "
            f"[Settings](TECHNICAL_APPENDIX.md#{cid.lower()}) · [Index](#1-computational-cases)"
            + (f" · [Cutoff results](#cutoff-{cid.lower()})" if cid[0] != "A" else ""),
            OBSERVATIONS[cid],
            table(("Lumerical R", "Power passes", "Max Δpower", "Max Δamplitude", "Max Δphase (°)"),
                  [(" · ".join(ranges), f"{sum(r['power_pass'] for r in pairs)}/{len(pairs)}",
                    peak("power"), peak("amplitude"), peak("phase_deg"))]),
            charts(cid, "published")]


def cutoff_section(rec, points, stats):
    cid = rec["case"]
    groups = defaultdict(dict)
    for p in points:
        groups[p["cutoff_nm"]][p["offset_nm"]] = p["lumerical"]
    rows = []
    for wl, group in sorted(groups.items()):
        left, right = group[-.001], group[.001]
        channels = left["threshold_power"]
        power = [100*sum(v[j] for v in channels.values()) for j in (0,1)]
        change = [100*(right["energy"]["forward"]["R"][j]-left["energy"]["forward"]["R"][j])
                  for j in (0,1)]
        rows.append((f"{wl:.6f}".rstrip("0").rstrip("."), ", ".join(channels),
                     *(f"{v:.4g}" for v in power+change)))
    extra = {"C04":" The fin is rotated 45°.", "C05":" The offset is 175 nm.",
             "B05":" The metal permittivity is fixed far outside the design band.",
             "B03":" Oblique incidence separates the positive and negative orders.",
             "C02":" Each listed cutoff closes eight channels across both ports.",
             "B06":" Both ports have the same exterior index."}.get(cid, "")
    return [f"### Cutoff {cid}", f"**{rec['title']}** · {len(points)} points · "
            f"{sum(p['within_original_band'] for p in points)} within the original band · "
            f"[Far field](#far-{cid.lower()}) · [Case index](#1-computational-cases)",
            f"Mean absolute differences from Lumerical are {stats['meent']:.4g} pp for meent "
            f"and {stats['grcwa']:.4g} pp for grcwa.{extra}",
            table(("Cutoff (nm)", "Closing channels", "Power s (%)", "Power p (%)", "ΔR s (pp)", "ΔR p (pp)"), rows),
            charts(cid, "rayleigh")]


def physical_checks(points):
    runs = [p["lumerical"] for p in points]
    balance = max(job["conservation_or_passivity_error"] for run in runs
                  for job in run["energy"].values())
    def residual(key):
        return max(v for run in runs for v in run["reciprocity_abs"].get(key, []))
    return (f"**Lumerical checks.** The largest energy or passivity residual is {balance:.3g}. "
            "For B05 and C01 the check allows absorption and flags only excess outgoing power. "
            f"The largest reciprocal power differences are {residual('reverse_T0'):.3g} for zero-order "
            f"transmission and {residual('reverse_order'):.3g} for the selected nonzero orders. "
            "These are fractions of incident power. [All 460 jobs](results/rayleigh_cpu/lumerical.csv).")


def convergence():
    with (ROOT/BASE/"refinement.csv").open() as f:
        data = list(csv.DictReader(f))
    rows = []
    for cid, solver in [("B02","meent"),("B05","meent"),("B04","grcwa"),("B06","meent"),("C02","meent")]:
        samples = [r for r in data if r["case"] == cid and r["solver"] == solver]
        configs = [f"{r['order']}/{r['grid']}/{r['slices']}" for r in samples]
        gaps = [f"{float(r['max_gap_pp']):.5g}" for r in samples]
        rows.append((cid, f"{float(samples[0]['nm']):.6f}".rstrip("0").rstrip("."), solver,
                     " → ".join(configs), " → ".join(gaps)))
    return ["## 4 Convergence analysis", NAV, "### Acceptance criteria for the far field",
            "Planar models use a Fresnel or multilayer reference with an absolute tolerance of 1e−8. "
            "Periodic models vary Fourier order, transverse grid and, where applicable, slice count independently. "
            "The usual refinement limits are 2.5e−4 in power and complex amplitude and 0.25° in phase. "
            "Cross-solver limits are 1e−3 and 0.5°. Both channel powers must reach 1e−4 for phase to count. "
            "Class C requires common eligibility across solvers. B02 and B05 use the indicated Li modes. "
            "[Detailed settings and retained native controls](TECHNICAL_APPENDIX.md#verification-method).",
            "![Agreement relative to tolerances](results/figures/convergence-agreement.png)",
            "### Five targeted Rayleigh checks",
            "Each row follows one wavelength. Read the settings as half-order/grid/slices. "
            "The gap is the largest absolute difference from Lumerical across total R and T for s and p at "
            "each matching setting. These maxima differ from the sweep means in Chapter 3.",
            table(("Case","nm","Solver","Settings","Maximum gap (pp)"),rows),
            "![Reflectance under two material operators](results/rayleigh_cpu/refinement.png)",
            "**Material treatment.** In B02 and B05 the direct discrete Fourier control in meent stays within "
            "3e−10 pp of Lumerical at the tested orders. The grcwa Li control follows native meent more closely. "
            "Lumerical also moves with order. Agreement at one truncation cannot establish a converged value.",
            "**Geometry and order.** For B04, doubling the slices at fixed order 32 reduces the grcwa gap more "
            "than doubling order at 16 slices. C02 improves as both transverse orders increase. The B06 meent gap "
            "stays near 0.00017 pp, so further work should vary the grid independently.",
            "**Reciprocity.** At 524 nm, a separate B02 measurement, the p-polarized reciprocal diffraction "
            "residual drops from 1.78e−4 to 1.20e−5 as half-order increases from 16 to 48. "
            "These selected checks leave the full sweep uncertified. "
            "[Refinement data](results/rayleigh_cpu/refinement.csv) · [Reproduction](results/rayleigh_cpu/README.md)",
            "### Supporting evidence",
            "The [technical appendix](TECHNICAL_APPENDIX.md) records per-solver errors, settings, software "
            "and the separate [near-field study](docs/nearfield.md). Local fields were investigated at six "
            "nominal configurations. Their results do not extend the far-field or cutoff point counts.", NAV]


def report_text(dataset):
    cases = dataset["cases"]
    stats = defaultdict(dict)
    with (ROOT/BASE/"overview.csv").open() as f:
        for row in csv.DictReader(f):
            stats[row["case"]][row["solver"]] = float(row["mean_abs_pp"])
    ray = defaultdict(list)
    for point in read_json(ROOT/BASE/"lumerical.json"):
        ray[point["case_id"]].append(point)
    pairs = [p for c in cases for rows in c["comparisons"].values() for p in rows]
    text = ["# RCWA cross-validation", NAV,
            "The far-field benchmark tests agreement after independent refinement. The Rayleigh sweep "
            "asks how the same periodic structures respond as diffraction channels close. "
            "Use the first study for pass counts and the second for sensitivity near a cutoff.",
            "## 1 Computational cases",
            "A planar stack has no lateral modulation, so its reflection and transmission can be checked "
            "against a thin-film calculation. A grating adds integer diffraction orders along one axis. "
            "A two-dimensional array adds a second order index, allowing multiple beams to close at once. "
            "Each bar sums the power of all propagating orders on one side of the structure.",
            "Each case ID opens its notebook. The scan bounds describe the model definition. Chapter 2 "
            "uses selected excitations within those bounds. Chapter 3 holds the geometry and angle fixed "
            "and varies wavelength around analytically predicted cutoffs.",
            "[Model files and geometry](cases/README.md) · [Conventions](docs/conventions.md) · "
            "[Download every chart](results/rayleigh_cpu/all_points.zip)"]
    for group, title in GROUPS.items():
        text += [f"### {group} · {title}", table(("Case","Period","Defined scan","Physical question","Results"),
                 [case_intro(c) for c in cases if c["case"].startswith(group)])]
    text += ["## 2 Far-field results", NAV,
             f"**{sum(x.get('full_pass',False) for x in pairs)} full comparisons pass across "
             f"{sum(len(c['points']) for c in cases)} excitations.** Each pair compares one open solver "
             "with Lumerical. Power covers R, T, absorption and propagating orders. Full comparisons also "
             "check complex amplitudes and eligible phases. Differences are absolute fractions unless marked "
             "as percentage points (pp).",
             "The two charts under each case show the first published point, s then p. The surrounding "
             "statistics cover the entire case. Blue denotes meent, green grcwa, purple torcwa, coral "
             "SPECTRA-RCWA and yellow Lumerical. [All points](results/benchmark.json)."]
    for c in cases:
        text += far_section(c)
    text += ["## 3 Rayleigh observations", NAV,
             "The 12 periodic cases cover 44 cutoff groups. At each cutoff we sample ±1, ±0.1, ±0.01 "
             "and ±0.001 nm. Exact grazing is excluded. Of 352 forward points, 280 lie outside the original "
             "bands and test numerical behavior with fixed permittivities. The 108 reverse jobs in B01, B02 "
             "and B04 check Lumerical reciprocity separately. [Sampling method](docs/rayleigh.md).",
             "The CPU sweep uses half-order 16 in 1D or 3 per axis in 2D and 512 grid samples per periodic "
             "axis. B04 uses 16 slices. The mean absolute gap weights both polarizations and R and T equally. "
             "Blank GPU slots are unmeasured and excluded. [Forward data](results/rayleigh_cpu/comparison.csv).",
             physical_checks([point for group in ray.values() for point in group]),
             "The two largest mean meent gaps occur for [B05](#cutoff-b05) and [B02](#cutoff-b02). "
             "Both sweeps lie outside their original bands. For [C02](#cutoff-c02) the closing channels "
             "include both reflected and transmitted beams. [Chapter 4](#4-convergence-analysis) "
             "examines the sensitivity of these results to numerical settings.",
             "![Case-level mean absolute gaps](results/rayleigh_cpu/overview.png)",
             "**Reading the tables.** Power is the sum over the listed closing channels 0.001 nm below "
             "each cutoff. ΔR is the change in total reflectance from 0.001 nm below to 0.001 nm above. "
             "Both come from [Lumerical](results/rayleigh_cpu/lumerical.json). The shared mask sets evanescent "
             "power to zero. The s and p charts show total R and T just below the lowest listed cutoff."]
    for c in cases:
        if c["case"] in ray:
            text += cutoff_section(c, ray[c["case"]], stats[c["case"]])
    return "\n\n".join(text + convergence()) + "\n"
