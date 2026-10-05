"""Dependency-free SVG diagnostics and atomic text artifacts for the CPU lane."""
from html import escape
import os

from .analysis_data import CUTOFFS, RULES, THRESHOLDS

COLORS = dict(zero="#757575", recent_rate="#16697a", cohort_mean="#ca6702")
COHORTS = ("historical_rank4", "current_N", "prospective_N")


def write_text(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with temporary.open("w") as stream:
        stream.write(content)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def text(x, y, value, size=12, fill="#222"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}">{escape(str(value))}</text>'


def document(width, height, elements):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" font-family="Arial,sans-serif">'
            f'<rect width="100%" height="100%" fill="white"/>{"".join(elements)}</svg>\n')


def gain_plot(rows):
    elements = [text(22, 25, "Fixed-rule future-gain predictions versus observed gain", 18)]
    for i, rule in enumerate(RULES):
        elements.append(text(22 + i * 250, 48, rule, 12, COLORS[rule]))
    for i, cohort in enumerate(COHORTS):
        for j, cutoff in enumerate(CUTOFFS):
            left, top, span = 58 + j * 340, 100 + i * 300, 225
            selected = [r for r in rows if r["cohort"] == cohort and r["cutoff_seconds"] == cutoff
                        and r.get("target") is not None and r.get("predictions") is not None]
            elements.append(text(left, top - 20, f"{cohort} · {cutoff//3600}h", 14))
            elements.append(f'<path d="M{left},{top}V{top+span}H{left+span}" fill="none" stroke="#777"/>')
            if not selected:
                elements.append(text(left + 12, top + 110, "No evaluated labels"))
                continue
            maximum = max([r["target"] for r in selected] +
                          [v for r in selected for v in r["predictions"].values()] + [1e-9]) * 1.08
            elements.append(f'<path d="M{left},{top+span}L{left+span},{top}" stroke="#aaa" stroke-dasharray="4 4"/>')
            elements += [text(left, top + span + 18, "0"), text(left + span - 35, top + span + 18, f"{maximum:.3g}"),
                         text(left - 42, top + 5, f"{maximum:.3g}"), text(left + 65, top + span + 35, "Observed gain")]
            for row in selected:
                x = left + span * row["target"] / maximum
                for rule in RULES:
                    y = top + span * (1 - row["predictions"][rule] / maximum)
                    title = escape(f"{row['run']} · {rule}: truth={row['target']:.8g}, prediction={row['predictions'][rule]:.8g}")
                    elements.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="4" fill="{COLORS[rule]}" opacity=".7"><title>{title}</title></circle>')
    elements.append(text(22, 995, "Y: predicted gain. Original loss units; each panel has its own scale. Repeated rows are visible, not independent bases."))
    return document(1060, 1020, elements)


def missed_plot(summaries):
    elements = [text(22, 26, "Missed late gains and false alarms at fixed diagnostic thresholds", 18),
                text(22, 49, "Cells show false negatives / positive rows, then false positives / negative rows. Counts include repeats.")]
    for i, cohort in enumerate(COHORTS):
        top = 85 + i * 275
        elements.append(text(22, top, cohort, 15))
        for j, rule in enumerate(RULES):
            elements.append(text(170 + j * 275, top, rule, 13, COLORS[rule]))
        for k, threshold in enumerate(THRESHOLDS):
            y = top + 35 + k * 68
            elements.append(text(22, y + 14, f"Gain ≥ {threshold:g}"))
            for j, rule in enumerate(RULES):
                selected = [d for s in summaries if s["cohort"] == cohort and s["rule"] == rule
                            for d in s["thresholds"] if d["threshold"] == threshold]
                fn = sum(d["false_negatives"] for d in selected)
                pos = sum(d["positive_rows"] for d in selected)
                fp = sum(d["false_positives"] for d in selected)
                neg = sum(d["negative_rows"] for d in selected)
                x = 160 + j * 275
                shade = "#f6d9c8" if pos and fn / pos > .5 else "#e9f0f2"
                elements.append(f'<rect x="{x}" y="{y-8}" width="250" height="55" fill="{shade}"/>')
                elements.append(text(x + 10, y + 10, f"Misses {fn}/{pos}" if pos else "Misses: no positive labels"))
                elements.append(text(x + 10, y + 30, f"False alarms {fp}/{neg}" if neg else "False alarms: no negative labels"))
    elements.append(text(22, 920, "Thresholds are diagnostics, not stopping gates. Missing prospective outcomes contribute no fabricated labels."))
    return document(1030, 945, elements)


def plots(output, rows, summaries):
    write_text(output / "forecast-gain.svg", gain_plot(rows))
    write_text(output / "missed-gain.svg", missed_plot(summaries))
