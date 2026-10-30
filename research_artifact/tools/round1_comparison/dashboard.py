"""Self-contained offline comparison with selectable convergence traces."""

import html
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from data import (
    OUT,
    URL,
    COLORS,
    LABELS,
    HIGHLIGHT,
    leader,
    names,
    loss,
    curve,
    minutes,
    within_rank,
    summary,
    number,
    validate,
)

validate()
fig = go.Figure()
for i, n in enumerate(names):
    upper = [int(r["sampled_upper_bound_run_count"]) for r in summary if r["participant_id"] == n]
    fig.add_trace(
        go.Scatter(
            x=minutes,
            y=curve[n],
            mode="lines+markers",
            name=LABELS.get(n, f"#{i + 1} {n}"),
            visible=True if n in HIGHLIGHT else "legendonly",
            line=dict(color=COLORS.get(n), width=3 if n in HIGHLIGHT else 1.5),
            customdata=upper,
            hovertemplate="%{x} minutes<br>Mean loss %{y:.5f}<br>%{customdata}/10 sampled upper bounds<extra>%{fullData.name}</extra>",
        )
    )
buttons = []
for title, selected in [("Highlights", HIGHLIGHT), ("Top ten", names[:10]), ("All 43", names)]:
    buttons.append(
        dict(label=title, method="update", args=[{"visible": [True if n in selected else "legendonly" for n in names]}])
    )
fig.update_layout(
    template="plotly_white",
    height=660,
    title="Select any participant to compare convergence",
    xaxis_title="Scored minutes",
    yaxis_title="Mean best feasible loss (lower is better)",
    xaxis=dict(tickvals=minutes),
    legend=dict(title="Click a name to toggle; double-click to isolate"),
    updatemenus=[dict(type="buttons", direction="right", x=0, y=1.13, buttons=buttons)],
    margin=dict(t=95, b=65, l=70, r=30),
)
fig2 = make_subplots(
    rows=1,
    cols=2,
    column_widths=[0.36, 0.64],
    horizontal_spacing=0.06,
    subplot_titles=["Mean ± 1 SEM across ten runs", "All 430 final losses · color = rank on each topology"],
)
labels = [f"#{i + 1:02} {n}" for i, n in enumerate(names)]
fig2.add_trace(
    go.Scatter(
        x=loss.mean(axis=1),
        y=labels,
        mode="markers",
        marker=dict(color=[COLORS.get(n, "#9ba8b6") for n in names], size=8),
        error_x=dict(type="data", array=[number(r, "score_sem") for r in leader]),
        hovertemplate="%{y}<br>Mean %{x:.6f}<extra></extra>",
    ),
    row=1,
    col=1,
)
fig2.add_trace(
    go.Heatmap(
        z=within_rank,
        x=list(range(1, 11)),
        y=labels,
        customdata=loss,
        colorscale="Cividis",
        reversescale=True,
        zmin=1,
        zmax=43,
        colorbar=dict(title="Run rank"),
        hovertemplate="%{y}<br>Run %{x}<br>Loss %{customdata:.6f}<br>Within-run rank %{z}<extra></extra>",
    ),
    row=1,
    col=2,
)
fig2.update_yaxes(autorange="reversed")
fig2.update_yaxes(showticklabels=False, row=1, col=2)
fig2.update_xaxes(title_text="Mean final loss", row=1, col=1)
fig2.update_xaxes(title_text="Shared official run / topology", dtick=1, row=1, col=2)
fig2.update_layout(template="plotly_white", height=1250, showlegend=False, margin=dict(l=165, t=70, r=85, b=70))

rows = "".join(
    "<tr>"
    + "".join(
        f"<td>{v}</td>"
        for v in [
            r["rank"],
            html.escape(r["participant_id"]),
            f"{float(r['mean_feasible_loss']):.5f}",
            f"{float(r['score_median']):.5f}",
            f"{float(r['maximum_run_score']):.5f}",
            f"{float(r['mean_evaluation_count']):,.0f}",
            f"{float(r['mean_feasible_fraction']):.1%}",
        ]
    )
    + "</tr>"
    for r in leader
)
images = [
    ("01-overview", "The main comparisons"),
    ("03-convergence", "Full-field convergence and zoom"),
    ("04-per-topology", "Individual topology trajectories"),
    ("05-new-submission-evidence", "New submission: independent development evidence"),
]
gallery = "".join(
    f'<section><h2>{caption}</h2><img src="{name}.png" alt="{caption}"></section>' for name, caption in images
)
page = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Learn2Design · Round 1 performance comparison</title><style>
body{margin:0;background:#f5f7fa;color:#172b40;font:16px/1.6 system-ui,sans-serif}main{max-width:1450px;margin:auto;padding:38px 28px}
h1{font-size:38px;line-height:1.15;margin-bottom:12px}h2{font-size:25px}p{max-width:1050px}.lead{font-size:20px;color:#4b6074}
section{background:white;border:1px solid #dbe2ea;border-radius:14px;padding:24px;margin:25px 0}img{width:100%;height:auto}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:15px}.card{padding:18px;background:white;border:1px solid #dbe2ea;border-radius:12px}
.big{display:block;font-size:30px;font-weight:700}.note{color:#526174;font-size:14px}a{color:#1766ab}table{border-collapse:collapse;width:100%;font-size:14px}
td,th{text-align:left;padding:8px 12px;border-bottom:1px solid #e4e9ef}th{position:sticky;top:0;background:#edf2f7}tr:nth-child(31){background:#fff0e6}
@media(max-width:700px){main{padding:20px 10px}.cards{grid-template-columns:repeat(2,1fr)}section{padding:12px}h1{font-size:28px}}
</style><main><p class="note">LEARN2DESIGN 2026 · OFFICIAL ROUND 1 DATA · 11 SEPTEMBER 2026</p>
<h1>Compare every submission on the same ten topologies</h1><p class="lead">43 participants, 430 final runs, six convergence checkpoints. Lower feasible loss is better.</p>
<div class="cards"><div class="card">Winner · jagarwal<span class="big">0.01967</span>Rank 1</div>
<div class="card">Reference · bohanlyu<span class="big">0.17976</span>Rank 4</div>
<div class="card">Our old submission<span class="big">0.88584</span>Rank 31</div>
<div class="card">Our new submission<span class="big">#213</span>Uploaded · official score pending</div></div>
<p><b>The old gap was broad and had a large worst-run component.</b> Rank 4 beat our old method on all ten runs.
Run 2 accounts for 51.1% of that mean-score gap, but excluding it would still leave our old nine-run mean at 0.56676.
That exclusion is a diagnostic, not a revised competition score.</p>
<p><b>Late progress matters.</b> Rank 4's reported mean fell from 0.25357 at two hours to 0.17976 at four hours.
The winner already reached 0.12653 by the one-hour checkpoint. These data describe performance; they do not reveal the winner's implementation.</p>
<p class="note">Our new method is shown only in the separate development plot: its A100 runs used different topologies from these official H100 runs.
Early checkpoints can be sampled upper bounds; lines connect the six reported points and do not reconstruct continuous traces. Missing feasible values are left missing.
Final scores include the organizer's fallback when applicable. SEM is not a paired significance test.</p>
<p><a href="comparison.pdf">Download the five-page PDF</a> · <a href="02-all-submissions.png">Full leaderboard image</a> · <a href="validation.json">Data validation</a> · SOURCE_LINK</p>
<section>CONVERGENCE<p class="note">Use the buttons or legend to choose methods. Hover for values and checkpoint precision; drag to zoom.</p></section>
<section><h2>Every final run</h2>HEATMAP</section>GALLERY
<section><h2>Official aggregate table</h2><div style="overflow:auto"><table><thead><tr><th>Rank</th><th>Participant</th><th>Mean</th><th>Median</th><th>Worst run</th><th>Mean evaluations</th><th>Feasible fraction</th></tr></thead><tbody>ROWS</tbody></table></div></section>
<p class="note">Pinned source commit 0e204134508073a1202aaca3cf0c7c5101e10d2b. All five source CSVs match the published manifest; all 43 means and SEMs were reconstructed from the 430 run scores.
The README changed after the release manifest, so its hash differs. Round 1 topologies are retired; later rounds use new hidden topologies.</p></main></html>"""
page = page.replace("SOURCE_LINK", f'<a href="{URL}">Pinned official source</a>')
page = page.replace("GALLERY", gallery).replace("ROWS", rows)
page = page.replace("HEATMAP", fig2.to_html(full_html=False, include_plotlyjs=False))
page = page.replace("CONVERGENCE", fig.to_html(full_html=False, include_plotlyjs=True))
(OUT / "index.html").write_text(page)
print(OUT / "index.html")
