"""Talk deck in layout E (STYLE.md, PICKS.md): sidebar = claim, context, one number; main = one visual.

Each slide: dict(claim, context, big, biglabel, main | anim, caption, notes | src). `anim` names an explainer id
(lib/scenes_*.py) whose svg + js become the main visual; `src` borrows speaker notes from src/<src>.html.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLIDES = HERE / "src"
sys.path[:0] = [str(HERE / "lib")]
from kit import data, runs_chart, speed_chart  # noqa: E402
from styles_light import TA  # noqa: E402

R, INK, MID, LIGHT, RULE = "#A51E37", "#111827", "#4B5563", "#9CA3AF", "#E5E7EB"
F = "Inter, Arial, sans-serif"


# Corrections to the old slides' notes (Dec 9 fact check); each old string must occur exactly once.
NOTE_FIX = {
    "rain": [(" This method was written by an AI coding agent in one of our harness experiments; the next slide has the paired numbers.",
              " The next slide has the paired numbers.")],
    "uifo": [("that is why the power limit, not the optimizer, sets our floor.", "so the power limit binds.")],
    "after": [("That would place third at 15 and 30 minutes and about fifth at four hours.",
               "That is on its own clock, without its few minutes of compile, so I give it no rank."),
              ("We closed the early gap and moved up at four hours", "We narrowed the early gap and moved up at four hours")],
    "rescomp": [("we get 0.045 deeper than our December 1 method at four hours, replicated on three clusters,",
                 "we get 0.045 deeper than the coarse-first method alone at four hours, in three runs on two clusters,")],
    "microscope": [("the control rerun stays in the same valley on 11 of 12 topologies.",
                    "in twenty-minute screens, a rerun of the control stays in the same valley on 11 of 12 topologies.")],
}


# Second round (GPT and Fable reviews, Dec 9).
for _sid, _pairs in {
    "task": [("no surface may carry more than 3.5 megawatts.", "no mirror may carry more than 3.5 megawatts.")],
    "lock": [("move a single tuning, a mirror position", "move a single tuning, its most sensitive one, a mirror position"),
             ("and at a hundredth of a degree up to +6. Click: and this is not one special tuning. Across 6,636 tunings in 125 deep designs, 83 percent",
              "and at a hundredth of a degree +5 to +7. Not every lock is this sharp, but locks are everywhere. Click: across our deep designs, about 80 percent of tunings"),
             ("most of them essentially exactly on it.", "most of them essentially exactly on it, even before we started forcing them there."),
             ("So whoever starts on the locks wins.", "So starting on the locks is necessary, though not sufficient.")],
    "donors": [("and use defaults elsewhere. We try all four rotations of the grid and keep the best fit.",
                "and elsewhere the donor's typical value for that kind of setting. Every donor also enters the library in all four rotations of its grid."),
               ("a copied tuning is still on its resonance", "a copied tuning usually stays on its resonance")],
    "gap": [("are already at −0.87 and then barely move. seament reaches the deep basin within an hour.",
             "are already at −0.87 and −0.86 and then barely move. seament is at −0.78 after one hour and −0.92 after two. Before four hours these official checkpoints are upper bounds.")],
    "uifo": [("and that reshapes the quantum noise; whether it is ponderomotive squeezing or an optical-spring gain, our ablations cannot separate.",
              "and that amplifies the detector's response to the signal many times over, while the noise barely changes.")],
    "carries": [("They sit in two or more four-kilometre arms in series running at the 3.5 megawatt limit, and radiation pressure on the light mirrors amplifies the signal.",
                 "The designs run two or more four-kilometre arms in series at the 3.5 megawatt limit, and radiation pressure on the light mirrors amplifies the signal.")],
    "divider": [("Everything so far was the competition.", "So far: the competition, and the physics of our designs.")],
    "speedbuys": [("About 40 percent of that gain comes without extra evaluations, because the solver is more accurate near resonance.",
                   "About 40 percent of that gain comes even at the same number of evaluations."),
                  ("would take about 1,250, thirteen times fewer;", "would take about 1,250, thirteen times fewer with the Round-3 speed-up, and on Round 4 it was 22 times;")],
    "rain": [("The ball picture from earlier, upgraded. Instead of dropping a few balls, we drop many:",
              "Picture the search as balls rolling on the loss landscape. We drop many:"),
             ("(rank correlation at least 0.99)", "(rank correlation at least 0.99 on starts and early designs)")],
    "rescomp": [("A copied tuning lands near a lock but rarely exactly on it, and we just saw",
                 "About three quarters of copied tunings already arrive on a lock, but the rest can be degrees away, and we just saw"),
                ("writes every tuning onto a lock before the search starts: the edge of its range, plus or minus 360 degrees, which is itself a resonance. That puts every start inside all of its locks at once.",
                 "writes every tuning to just inside the edge of its range, plus or minus 360 degrees, before the search starts; for mirrors that is a resonance, and the optimiser does not easily leave it. That puts every start next to all of its locks at once.")],
    "tried": [("fourteen ideas that change how the time is spent: racing, selection, crossover, restarts, niches, and the deeper library alone.",
               "fourteen other changes on top of coarse-first: racing, selection, crossover, restarts, niches, donor choice and the deeper library alone."),
              ("or they are clearly worse. How the four hours are scheduled barely matters.",
               "or three of them are clearly worse. Once coarse-first is in place, further rescheduling barely matters.")],
    "tried2": [("nineteen variants, and eighteen of them are left of zero; the last one sits at zero. The best,",
                "nineteen variants, all at or left of zero, and four clear the rerun noise; they share one idea, so they are not nineteen independent confirmations. The deepest,"),
               ("and four times with the deeper library at −0.053.",
                "and four times with the deeper library at −0.053; whether the wider hand-over itself matters is not resolved."),
               ("how the four hours are scheduled barely matters.", "further rescheduling barely matters.")],
    "microscope": [("One idea led by 0.13 at five minutes and was 0.05 behind by twenty.",
                    "One idea led by 0.13 at five minutes and was 0.05 behind by twenty. And the other way round: the twenty-minute screen missed resonance completion, our one real gain, which only shows at four hours. Slow-start methods need the full horizon."),
                   ("about 0.04 per topology at five minutes and 0.08 at twenty.", "about 0.04 per topology at five minutes and 0.08 at twenty on one cluster, a bit more on the others."),
                   ("The atlas over all recorded evaluations:", "The atlas over all archived endpoints, grouped by power route:")],
    "leaders": [("First place shows no such dependence: their designs work just as well on plain beamsplitters.",
                 "First place's scores show no such dependence, although we have never seen their designs, and ten cases make any correlation rough."),
                ("and three times deeper donors add nothing. So the next step is structural:",
                 "and three times as many deep donors add nothing. So my hypothesis is structural:")],
    "after": [("averaged over eight runs on three clusters.", "averaged over eight runs on three clusters, four of them with the deeper library."),
              ("would place fifth. We narrowed", "would place fifth, even with compile time charged. And it is not tuned to these ten: on 95 fresh topologies the same method reaches a median of −0.72. We narrowed")],
    "open": [("Every batch and idea after the deadline, 149 batches and 74 ideas,", "Every batch and idea in our research toolkit since late November, 149 batches and 74 ideas,")],
}.items():
    NOTE_FIX.setdefault(_sid, []).extend(_pairs)


def notes(sid):
    s = (SLIDES / f"{sid}.html").read_text()
    m = re.search(r"<aside>(.*?)</aside>", s, re.S)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""
    for old, new in NOTE_FIX.get(sid, []):
        assert t.count(old) == 1, (sid, old)
        t = t.replace(old, new)
    return t


def svg_of(sid, i=0):
    """The i-th <svg> of an old slide, with SMIL animations removed (end state)."""
    s = (SLIDES / f"{sid}.html").read_text()
    out = re.findall(r"<svg.*?</svg>", s, re.S)[i]
    out = re.sub(r"<animate[^>]*/>", "", out)
    return re.sub(r'style="position:absolute;[^"]*"', "", out)


def time_chart(lines, labels, w=1080, h=600, vw=1260):
    """Mean best loss vs minutes, data in the old slides' coordinates (x = min * 250 / 60, y = 160 - 400 * loss)."""
    k = w / vw
    g = [f'<line x1="0" x2="1000" y1="{y}" y2="{y}" stroke="{c}" stroke-width="2"/>' for y, c in ((160, "#C4C8CF"), (360, RULE), (560, RULE))]
    g += [f'<text x="-24" y="{y + 11}" font-size="{28 / k:.0f}" fill="{LIGHT}" text-anchor="end" font-family="{F}">{s}</text>' for y, s in ((160, "0"), (360, "−0.5"), (560, "−1.0"))]
    g += [f'<text x="{x}" y="{620}" font-size="{28 / k:.0f}" fill="{LIGHT}" text-anchor="middle" font-family="{F}">{s}</text>'
          for x, s in ((62.5, "15 min"), (250, "1 h"), (500, "2 h"), (1000, "4 h"))]
    g.append(f'<rect x="0" y="0" width="62.5" height="560" fill="{R}" opacity="0.08"/>')
    for pts, col, wd, extra in lines:
        g.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{wd}" stroke-linejoin="round" {extra}/>')
    for x, y, s, col, wt, anchor in labels:
        g.append(f'<text x="{x}" y="{y}" font-size="{30 / k:.0f}" fill="{col}" font-weight="{wt}" text-anchor="{anchor}" font-family="{F}">{s}</text>')
    return f'<svg width="{w}" height="{h}" viewBox="-130 -30 {vw} {h / k:.0f}" style="overflow:visible">{"".join(g)}</svg>'


def _polys(sid):
    return re.findall(r'<polyline points="([^"]+)"', (SLIDES / f"{sid}.html").read_text())


def bars(rows, scale=0.7, width=620):
    """Horizontal loss bars: rows of (label, sub, value, colour)."""
    out = []
    for lab, sub, v, col in rows:
        if lab is None:
            out.append(f'<p style="font-size:28px;color:{LIGHT};margin:18px 0 0;font-weight:600">{sub}</p>')
            continue
        out.append(f'<div style="display:grid;grid-template-columns:380px {width}px 1fr;align-items:center;column-gap:20px;padding:10px 0">'
                   f'<div><p style="font-size:30px;color:{INK};font-weight:600;line-height:1.2">{lab}</p><p style="font-size:28px;color:{LIGHT};line-height:1.2">{sub}</p></div>'
                   f'<div style="height:44px;width:{abs(v) / scale * width:.0f}px;background:{col}"></div>'
                   f'<p style="font-size:34px;font-weight:700;color:{col if col == R else INK}">{"−" if v < 0 else "+"}{abs(v):.2f}</p></div>')
    return '<div style="display:flex;flex-direction:column">' + "".join(out) + "</div>"


def rows_list(items, numbered=True):
    out = []
    for i, (a, b) in enumerate(items):
        n = f'<p style="font-size:52px;font-weight:700;color:{R};width:60px;line-height:1">{i + 1}</p>' if numbered else ""
        out.append(f'<div style="display:flex;gap:32px;align-items:baseline;padding:26px 0;border-top:2px solid {INK if i == 0 else RULE}">{n}'
                   f'<div><p style="font-size:40px;color:{INK};font-weight:600;line-height:1.2">{a}</p><p style="font-size:30px;margin-top:6px">{b}</p></div></div>')
    return "<div>" + "".join(out) + "</div>"


def facts(items, col=260):
    return "<div>" + "".join(
        f'<div style="display:grid;grid-template-columns:{col}px 1fr;align-items:baseline;column-gap:36px;padding:26px 0;border-top:2px solid {INK if i == 0 else RULE}">'
        f'<p style="font-size:72px;font-weight:700;color:{R if i == len(items) - 1 else INK};letter-spacing:-2px;line-height:1">{a}</p><p style="font-size:32px">{b}</p></div>'
        for i, (a, b) in enumerate(items)) + "</div>"


def box(title, lines, hot=False):
    return (f'<div style="border:3px solid {R if hot else INK};border-radius:12px;padding:24px 32px;background:{"#FBF3F4" if hot else "#fff"}">'
            f'<p style="font-size:36px;font-weight:700;color:{R if hot else INK}">{title}</p>'
            + "".join(f'<p style="font-size:29px;line-height:1.35;margin-top:4px">{x}</p>' for x in lines) + "</div>")


def arrow(down, up):
    return (f'<div style="display:flex;justify-content:center;gap:120px;padding:10px 0">'
            f'<p style="font-size:28px;color:{MID}"><span style="font-size:36px;color:{INK}">↓</span> {down}</p>'
            f'<p style="font-size:28px;color:{MID}"><span style="font-size:36px;color:{R}">↑</span> {up}</p></div>')


def _uifo_svg():
    s = svg_of("uifo").replace(chr(39) + "640" + chr(39), "600").replace(chr(34) + "640" + chr(34), chr(34) + "600" + chr(34))
    s = s.replace('font-weight="700" font-family="Inter, Arial, sans-serif">1</text>', 'font-weight="700" font-family="Inter, Arial, sans-serif">10 g</text>', 1)
    s = s.replace('font-weight="700" font-family="Inter, Arial, sans-serif">2</text>', 'font-weight="700" font-family="Inter, Arial, sans-serif">3.5 MW</text>')
    return s.replace('fill="#A51E37" text-anchor="start" font-weight="700"', 'fill="#A51E37" stroke="#fff" stroke-width="0.9" paint-order="stroke" text-anchor="start" font-weight="700"')


def _lock_physics_svg():
    """Arm sketch plus a schematic resonance peak (power in the arm vs mirror position)."""
    g = [f'<rect x="60" y="40" width="22" height="150" rx="3" fill="#D1D5DB" stroke="{INK}" stroke-width="2"/>',
         f'<rect x="1018" y="40" width="22" height="150" rx="3" fill="#D1D5DB" stroke="{INK}" stroke-width="2"/>']
    for k in range(7):
        y0, y1 = 60 + 16 * k, 68 + 16 * k
        g.append(f'<polyline points="82,{y0} 1018,{y0 + 4} 82,{y1}" fill="none" stroke="{R}" stroke-width="{2 + k * 0.9:.1f}" opacity="{0.35 + k * 0.09:.2f}"/>')
    g.append(f'<text x="550" y="26" font-size="30" fill="{INK}" font-weight="600" text-anchor="middle" font-family="{F}">one 4 km arm: the light makes many round trips</text>')
    g.append(f'<text x="550" y="232" font-size="30" fill="{R}" font-weight="700" text-anchor="middle" font-family="{F}">in step, every pass adds up: 120 W becomes 3.5 MW</text>')
    pts = " ".join(f"{100 + i * 4.5:.1f},{560 - 230 / (1 + ((i - 100) / 22) ** 2):.1f}" for i in range(201))
    g.append(f'<rect x="547" y="322" width="6" height="238" fill="{R}"/>')
    g.append(f'<line x1="100" x2="1000" y1="560" y2="560" stroke="{LIGHT}" stroke-width="2"/>')
    g.append(f'<polyline points="{pts}" fill="none" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>')
    g.append(f'<text x="100" y="304" font-size="28" fill="{MID}" font-family="{F}">light in the arm</text>')
    g.append(f'<text x="550" y="600" font-size="28" fill="{MID}" text-anchor="middle" font-family="{F}">position of one mirror along the beam</text>')
    for y, col, t in ((345, INK, "resonance ≈ 100 pm"), (375, INK, "half-width"), (435, R, "red: beats Voyager,"), (465, R, "only a 6 pm window")):
        g.append(f'<text x="100" y="{y}" font-size="25" fill="{col}" font-weight="700" font-family="{F}">{t}</text>')
    return f'<svg width="1100" height="620" viewBox="0 0 1100 620">{"".join(g)}</svg>'


def _water_svg():
    """Sketch: a 1-D landscape; water pools in every dip, not only the deepest one."""
    import math
    def f(x):
        y = 0.35 * math.sin(x * 0.9) + 0.22 * math.sin(x * 2.3 + 1) + 0.04 * x
        return y - 1.9 * math.exp(-((x - 7.6) / 0.18) ** 2)
    X = [i * 0.02 for i in range(501)]
    PX = lambda x: 60 + x * 98
    PY = lambda y: 280 - y * 140
    g = []
    # puddles: fill each local minimum up to its lower rim
    ys = [f(x) for x in X]
    i = 1
    while i < len(X) - 1:
        if ys[i] < ys[i - 1] and ys[i] <= ys[i + 1]:
            l, r = i, i
            while l > 0 and ys[l - 1] >= ys[l]: l -= 1
            while r < len(X) - 1 and ys[r + 1] >= ys[r]: r += 1
            lvl = min(ys[l], ys[r]) - 0.03
            pts = [(X[k], ys[k]) for k in range(l, r + 1) if ys[k] < lvl]
            if len(pts) > 1:
                poly = " ".join(f"{PX(x):.1f},{PY(y):.1f}" for x, y in pts)
                g.append(f'<polygon points="{PX(pts[0][0]):.1f},{PY(lvl):.1f} {poly} {PX(pts[-1][0]):.1f},{PY(lvl):.1f}" fill="#3B82F6" opacity="0.45"/>')
            i = r
        i += 1
    g.append('<polyline points="' + " ".join(f"{PX(x):.1f},{PY(y):.1f}" for x, y in zip(X, ys)) + f'" fill="none" stroke="{INK}" stroke-width="4"/>')
    for k in range(24):
        x = 0.4 + k * 0.41
        g.append(f'<circle cx="{PX(x):.1f}" cy="{40 + (k * 37) % 60}" r="6" fill="#3B82F6" opacity="0.7"/>')
    g.append(f'<text x="560" y="560" font-size="30" fill="{R}" font-weight="700" text-anchor="middle" font-family="{F}">every drop needs the loss where it lands</text>')
    g.append(f'<text x="60" y="600" font-size="28" fill="{MID}" font-family="{F}">one design setting</text>')
    return f'<svg width="1100" height="620" viewBox="0 0 1100 620">{"".join(g)}</svg>'


def _steps_table():
    rows = [("1", "Library", "278 designs from earlier runs, most also rotated", "before the run"),
            ("2", "Transfer", "copy the 203 most promising onto the new grid, plus 16 random starts", "0 min"),
            ("3", "Screening", "a tournament of short Adam runs, 219 → 96 → 32 → 16", "first 11–20 min"),
            ("4", "Parallel descent", "16 runs share the GPU, and stalled runs get replaced", "until 80 min"),
            ("5", "Commit", "once a run beats Voyager, the best one or two get the whole GPU", "from 80 min"),
            ("6", "Finish", "the best run keeps going next to a copy with a decaying step size", "from 3 h")]
    return '<table style="border-collapse:collapse;width:100%">' + "".join(
        f'<tr style="border-top:2px solid {INK if i == 0 else RULE}">'
        f'<td style="padding:18px 20px 18px 0;font-size:44px;font-weight:700;color:{R};vertical-align:top;width:50px">{n}</td>'
        f'<td style="padding:22px 24px 18px 0;font-size:32px;font-weight:700;color:{INK};vertical-align:top;width:270px">{a}</td>'
        f'<td style="padding:22px 24px 18px 0;font-size:29px;color:{MID};vertical-align:top">{b}</td>'
        f'<td style="padding:22px 0 18px;font-size:28px;font-weight:600;color:{INK};vertical-align:top;white-space:nowrap;text-align:right">{t}</td></tr>'
        for i, (n, a, b, t) in enumerate(rows)) + "</table>"


def _tournament_svg():
    """Full funnel of the submitted method: screening rungs (AUDITION_RUNGS) then commit and solo (submission.py)."""
    g = []
    def block(x0, n, cols, colour_of, top=120, sp=15):
        for k in range(n):
            cx, cy = x0 + (k % cols) * sp, top + (k // cols) * sp
            c, fill = colour_of(k)
            g.append(f'<circle cx="{cx}" cy="{cy}" r="5.5" fill="{fill}" stroke="{c}" stroke-width="2"/>')
    def arr(x1, x2, lab, y=200):
        g.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{MID}" stroke-width="2.5" marker-end="url(#ta)"/>')
        top, _, bot = lab.rpartition(" ")
        g.append(f'<text x="{(x1 + x2) / 2}" y="{y - 14}" font-size="26" fill="{INK}" font-weight="700" text-anchor="middle" font-family="{F}">{top}</text>')
        g.append(f'<text x="{(x1 + x2) / 2}" y="{y + 32}" font-size="22" fill="{MID}" text-anchor="middle" font-family="{F}">{bot}</text>')
    rnd = set(range(6, 219, 14))
    block(20, 219, 12, lambda k: (LIGHT, "#fff") if k in rnd else (R, R))
    arr(207, 300, "20 steps")
    block(312, 96, 8, lambda k: (MID, MID))
    arr(437, 532, "+30 steps")
    block(545, 32, 4, lambda k: (MID, MID))
    arr(610, 705, "+40 steps")
    block(718, 16, 4, lambda k: (R, R))
    arr(778, 852, "at 80 min")
    block(862, 2, 1, lambda k: (R, R))
    arr(873, 937, "at 3 h")
    block(950, 2, 1, lambda k: (R, R) if k == 0 else (R, "#fff"))
    for x, t in ((102, "219"), (365, "96"), (568, "32"), (741, "16"), (862, "2"), (950, "1")):
        g.append(f'<text x="{x}" y="80" font-size="34" font-weight="700" fill="{INK}" text-anchor="middle" font-family="{F}">{t}</text>')
    # time brackets
    for x1, x2, lab in ((14, 705, "screening, about 8,500 evaluations"), (845, 990, "until 4 h")):
        g.append(f'<path d="M{x1},430 v12 H{x2} v-12" fill="none" stroke="{LIGHT}" stroke-width="2"/>')
        g.append(f'<text x="{(x1 + x2) / 2}" y="474" font-size="24" fill="{MID}" text-anchor="middle" font-family="{F}">{lab}</text>')
    g.append(f'<circle cx="26" cy="526" r="7" fill="{R}"/><text x="42" y="535" font-size="24" fill="{MID}" font-family="{F}">copied from the library</text>')
    g.append(f'<circle cx="340" cy="526" r="7" fill="#fff" stroke="{LIGHT}" stroke-width="2"/><text x="356" y="535" font-size="24" fill="{MID}" font-family="{F}">random</text>')
    g.append(f'<circle cx="490" cy="526" r="7" fill="#fff" stroke="{R}" stroke-width="2"/><text x="506" y="535" font-size="24" fill="{MID}" font-family="{F}">copy of the best run with a decaying step size</text>')
    d = f'<defs><marker id="ta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{MID}"/></marker></defs>'
    return f'<svg width="1000" height="550" viewBox="0 0 1000 550">{d}{"".join(g)}</svg>'


def _swap_svg():
    """Step 4 donor kicks (submission.py: KICK_PATIENCE 0.05, KICK_FRACTION 0.34 of 8, DEME_B_SCHEDULE 0.32,
    KICK_NOISE 0.7; kicks stop at the commit)."""
    g = []
    def team(y, title, rule):
        g.append(f'<text x="0" y="{y}" font-size="30" font-weight="700" fill="{INK}" font-family="{F}">{title}</text>')
        g.append(f'<text x="0" y="{y + 40}" font-size="26" fill="{MID}" font-family="{F}">{rule}</text>')
        for k in range(8):
            cx, cy = 30 + k * 62, y + 110
            worst = k >= 5
            g.append(f'<circle cx="{cx}" cy="{cy}" r="22" fill="{"#fff" if worst else R}" stroke="{LIGHT if worst else R}" stroke-width="3"/>')
            if worst:
                g.append(f'<path d="M{cx - 12},{cy - 12} L{cx + 12},{cy + 12} M{cx + 12},{cy - 12} L{cx - 12},{cy + 12}" stroke="{LIGHT}" stroke-width="3"/>')
        g.append(f'<line x1="530" y1="{y + 110}" x2="640" y2="{y + 110}" stroke="{MID}" stroke-width="2.5" marker-end="url(#sa)"/>')
        for k in range(3):
            cx = 670 + k * 62
            g.append(f'<circle cx="{cx}" cy="{y + 110}" r="22" fill="{R}" fill-opacity="0.35" stroke="{R}" stroke-width="3" stroke-dasharray="6 4"/>')
        g.append(f'<text x="732" y="{y + 168}" font-size="24" fill="{MID}" text-anchor="middle" font-family="{F}">3 new library copies</text>')
    team(40, "Team A, runs 1 to 8", "swaps when its best has not improved for 12 minutes")
    team(290, "Team B, runs 9 to 16", "swaps on a fixed schedule, at 77 and 125 minutes")
    g.append(f'<text x="0" y="540" font-size="26" fill="{INK}" font-family="{F}">The worst 3 runs of the team are dropped. The swapping stops at the commit.</text>')
    d = f'<defs><marker id="sa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{MID}"/></marker></defs>'
    return f'<svg width="1000" height="560" viewBox="0 0 1000 560">{d}{"".join(g)}</svg>'


def _early_svg():
    """First 15 minutes of the submitted method: screening vs descent, measured screening time."""
    X = lambda m: 60 + m * 60
    g = [f'<rect x="{X(0)}" y="120" width="{X(10.8) - X(0)}" height="90" fill="#E5E7EB"/>',
         f'<rect x="{X(10.8)}" y="120" width="{X(15) - X(10.8)}" height="90" fill="{R}" opacity="0.85"/>',
         f'<text x="{(X(0) + X(10.8)) / 2}" y="174" font-size="30" font-weight="700" fill="{INK}" text-anchor="middle" font-family="{F}">screening 219 starts</text>',
         f'<text x="{(X(10.8) + X(15)) / 2}" y="174" font-size="26" font-weight="700" fill="#fff" text-anchor="middle" font-family="{F}">16 descend</text>']
    for m in (0, 5, 10, 15):
        g.append(f'<text x="{X(m)}" y="250" font-size="26" fill="{MID}" text-anchor="middle" font-family="{F}">{m} min</text>')
    g.append(f'<text x="{X(0)}" y="90" font-size="28" fill="{MID}" font-family="{F}">our submitted method, first 15 minutes, our H100 reruns</text>')
    g.append(f'<text x="{X(0)}" y="350" font-size="34" font-weight="700" fill="{INK}" font-family="{F}">after 15 min we were at +0.33, 2nd and 3rd place near −0.86</text>')
    g.append(f'<text x="{X(0)}" y="420" font-size="30" fill="{MID}" font-family="{F}">with our fast solver: under a minute, plus compiling</text>')
    return f'<svg width="1040" height="460" viewBox="0 0 1040 460">{"".join(g)}</svg>'


def _rotations_svg():
    """One solved 3x3 layout and its three grid rotations; each part keeps its settings."""
    base = [["circ", "BS", "BS"], ["circ", "BS", "BS"], ["circ", "circ", "BS"]]
    rot = lambda m: [list(r) for r in zip(*m[::-1])]
    grids = [base]
    for _ in range(3):
        grids.append(rot(grids[-1]))
    g = []
    for n, m in enumerate(grids):
        x0, y0 = 30 + n * 250, 120
        for r in range(3):
            for c in range(3):
                x, y = x0 + c * 66, y0 + r * 66
                hot = n == 0
                g.append(f'<rect x="{x}" y="{y}" width="58" height="58" rx="6" fill="{"#FBF3F4" if hot else "#fff"}" stroke="{R if hot else INK}" stroke-width="2"/>')
                g.append(f'<text x="{x + 29}" y="{y + 36}" font-size="20" fill="{INK}" text-anchor="middle" font-family="{F}">{m[r][c]}</text>')
        g.append(f'<text x="{x0 + 95}" y="{y0 + 240}" font-size="26" fill="{R if n == 0 else MID}" font-weight="{700 if n == 0 else 400}" text-anchor="middle" font-family="{F}">{"solved design" if n == 0 else f"turned {90 * n}°"}</text>')
    g.append(f'<text x="30" y="70" font-size="30" font-weight="600" fill="{INK}" font-family="{F}">each part keeps its settings, the whole layout turns</text>')
    return f'<svg width="1000" height="420" viewBox="0 0 1000 420">{"".join(g)}</svg>'


def _bench_table():
    rows = [("Gradient, 3×3 grid, A100", "9.9 ms", "202 ms", "no GPU"),
            ("Designs per second, 3×3 grid, A100", "≈ 190", "10 (batch 8 max)", "no GPU"),
            ("Gradient, aLIGO, CPU", "2.4 ms", "43 ms", "1,170 ms"),
            ("Peak memory per gradient, aLIGO", "35 MiB", "756 MiB", "149 MiB"),
            ("Voyager, 1,000 frequencies, A100", "61 designs/s", "out of memory", "no GPU"),
            ("Install size", "51 MiB", "594 MiB", "472 MiB")]
    head = (f'<tr><td></td>' + "".join(f'<td style="padding:0 0 14px 20px;font-size:28px;font-weight:700;color:{c};text-align:right">{h}</td>'
                                         for h, c in (("ours", R), ("Differometor", INK), ("Finesse", INK))) + '</tr>')
    body = "".join(
        f'<tr style="border-top:2px solid {INK if i == 0 else RULE}"><td style="padding:16px 0;font-size:28px;color:{MID}">{a}</td>'
        f'<td style="padding:16px 0 16px 20px;font-size:30px;font-weight:700;color:{R};text-align:right;white-space:nowrap">{b}</td>'
        f'<td style="padding:16px 0 16px 20px;font-size:28px;color:{INK};text-align:right">{c}</td>'
        f'<td style="padding:16px 0 16px 20px;font-size:28px;color:{INK};text-align:right;white-space:nowrap">{d}</td></tr>'
        for i, (a, b, c, d) in enumerate(rows))
    return f'<table style="border-collapse:collapse;width:100%">{head}{body}</table>'


def _ideaspace_svg():
    """HX1 dev rounds (hx1-20261126/readout-dev.txt): primary family label per round, long vs steered arm."""
    fams = [("LIB", "copying"), ("PHYS", "physics"), ("READOUT", "readout"), ("LOCK", "locks"), ("CHART", "coords"),
            ("GEN", "generative"), ("SURR", "surrogate"), ("MF", "racing"), ("FREQ", "frequency"), ("FLOOD", "flooding"),
            ("DYN", "Langevin"), ("GLOBAL", "hopping"), ("POP", "evolution"), ("QN", "L-BFGS")]
    long_ = {"MF": 12, "LOCK": 6, "POP": 1, "LIB": 1}
    steer = {"MF": 6, "POP": 2, "CHART": 2, "LIB": 2, "LOCK": 1, "SURR": 1, "GLOBAL": 1, "READOUT": 1, "DYN": 1,
             "GEN": 1, "FLOOD": 1, "QN": 1}
    g = []
    def panel(y0, title, counts, colour):
        g.append(f'<text x="0" y="{y0}" font-size="30" font-weight="700" fill="{INK}" font-family="{F}">{title}</text>')
        for i, (key, lab) in enumerate(fams):
            x, y = (i % 7) * 143, y0 + 22 + (i // 7) * 118
            n = counts.get(key, 0)
            g.append(f'<rect x="{x}" y="{y}" width="133" height="108" rx="8" fill="{"#fff" if n else "#F3F4F6"}" '
                     f'stroke="{colour if n else RULE}" stroke-width="{2.5 if n else 1.5}"/>')
            g.append(f'<text x="{x + 66}" y="{y + 30}" font-size="22" fill="{INK if n else LIGHT}" text-anchor="middle" font-family="{F}">{lab}</text>')
            for k in range(n):
                g.append(f'<circle cx="{x + 24 + (k % 5) * 21}" cy="{y + 52 + (k // 5) * 20}" r="7.5" fill="{colour}"/>')
    panel(34, "One agent on its own: 4 of 14 families", long_, R)
    panel(356, "A different family handed over each round: 12 of 14", steer, MID)
    g.append(f'<circle cx="10" cy="636" r="7.5" fill="{MID}"/><text x="26" y="644" font-size="24" fill="{MID}" font-family="{F}">one round, placed by the family of its method</text>')
    return f'<svg width="1000" height="652" viewBox="0 0 1000 652">{"".join(g)}</svg>'


def _krenn_svg():
    """Idea-space map in the style of Krenn's 'space of all possible experiments'. Family regions are schematic;
    which ones each agent used and the round counts are from hx1-20261126/readout-dev.txt."""
    def star(x, y, r=13):
        import math
        pts = " ".join(f"{x + (r if k % 2 == 0 else r * 0.45) * math.sin(k * math.pi / 5):.1f},"
                       f"{y - (r if k % 2 == 0 else r * 0.45) * math.cos(k * math.pi / 5):.1f}" for k in range(10))
        return f'<polygon points="{pts}" fill="{INK}"/>'
    # (cx, cy, rx, ry, used alone, used when handed a family)
    regions = [(330, 235, 100, 62, True, True),   # racing, 12 rounds alone
               (440, 305, 58, 38, True, True),    # locks, 6
               (250, 305, 40, 28, True, True),    # copying
               (405, 160, 36, 25, True, True),    # evolution
               (610, 120, 42, 28, False, True), (820, 250, 46, 30, False, True), (700, 360, 46, 30, False, True),
               (560, 395, 40, 26, False, True), (140, 235, 38, 26, False, True), (880, 330, 36, 25, False, True),
               (630, 250, 46, 30, False, True), (215, 395, 36, 24, False, True)]
    g = [f'<ellipse cx="500" cy="260" rx="485" ry="235" fill="#F3F4F6" stroke="{MID}" stroke-width="2"/>']
    for cx, cy, rx, ry, alone, handed in regions:
        if alone:
            g.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{R}" fill-opacity="0.28" stroke="{R}" stroke-width="2.5"/>')
        if handed:
            g.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx + 7}" ry="{ry + 7}" fill="none" stroke="{MID}" stroke-width="2.5" stroke-dasharray="7 6"/>')
    for x, y in ((285, 215), (770, 105), (905, 250), (120, 330), (515, 460), (470, 85), (790, 410), (255, 150), (700, 190), (600, 330)):
        g.append(star(x, y))
    g.append(f'<text x="355" y="252" font-size="26" font-weight="600" fill="{R}" text-anchor="middle" font-family="{F}">racing</text>')
    g.append(f'<text x="500" y="478" font-size="24" fill="{MID}" text-anchor="middle" font-family="{F}" dy="40">space of all possible search methods</text>')
    ly = 570
    g.append(f'<ellipse cx="30" cy="{ly}" rx="22" ry="14" fill="{R}" fill-opacity="0.28" stroke="{R}" stroke-width="2.5"/>'
             f'<text x="66" y="{ly + 9}" font-size="26" fill="{INK}" font-family="{F}">explored by one agent on its own: 4 of 14 families</text>')
    g.append(f'<ellipse cx="30" cy="{ly + 44}" rx="22" ry="14" fill="none" stroke="{MID}" stroke-width="2.5" stroke-dasharray="7 6"/>'
             f'<text x="66" y="{ly + 53}" font-size="26" fill="{INK}" font-family="{F}">explored when we handed it families to try: 12 of 14</text>')
    g.append(star(30, ly + 88, 14) + f'<text x="66" y="{ly + 97}" font-size="26" fill="{INK}" font-family="{F}">a method that reaches a deep valley, unknown in advance</text>')
    return f'<svg width="1000" height="700" viewBox="0 0 1000 700">{"".join(g)}</svg>'


def _search_fig():
    """Poster Figure 5 renders (poster/A1/fig3d_a1.py), with x on the stopped runs. Coarse mesh = loss on 10 frequencies,
    fine red patch = loss on all 50. Schematic: the mesh shows how precisely the loss is measured, not where we sample."""
    import base64
    import json
    anchors = json.loads((HERE / "assets/fig5_anchors.json").read_text())
    heads = [("1", "Start", "at copied designs", "10 frequencies", MID),
             ("2", "Stop", "the ones stuck high", "10 frequencies", MID),
             ("3", "Check", "the best in its valley", "all 50 frequencies", R)]
    cols = []
    for k, title, sub, tag, col in heads:
        a = anchors[k]
        w, h, d = a["w"], a["h"], a["w"] * 0.013
        xs = "".join(f'<path d="M{x-d:.1f},{y-d:.1f}L{x+d:.1f},{y+d:.1f}M{x-d:.1f},{y+d:.1f}L{x+d:.1f},{y-d:.1f}" '
                     f'stroke="#444" stroke-width="{w*0.005:.1f}" fill="none"/>'
                     for b in a.get("balls", []) if b["st"] == "stop" for x, y in [b["p"]] if d < x < w - d and d < y < h - d)
        img = base64.b64encode((HERE / f"assets/fig5_{k}.png").read_bytes()).decode()
        frame = ";border-radius:10px;outline:2px solid #bdbdbd" if k == "3" else ""
        cols.append(
            f'<div style="width:320px"><p style="font-size:30px;font-weight:700;color:{INK}">'
            f'<span style="display:inline-block;width:40px;height:40px;border-radius:20px;background:{R};color:#fff;'
            f'text-align:center;line-height:40px;font-size:24px;margin-right:12px">{k}</span>{title}</p>'
            f'<p style="font-size:24px;color:{MID};margin:4px 0 14px 52px">{sub}</p>'
            f'<div style="height:320px;display:flex;align-items:center"><div style="position:relative;width:320px;height:{320*h/w:.0f}px"><img src="data:image/png;base64,{img}" '
            f'style="display:block;width:100%;height:100%{frame}"><svg viewBox="0 0 {w} {h}" '
            f'style="position:absolute;inset:0;width:100%;height:100%">{xs}</svg></div></div>'
            f'<p style="font-size:26px;font-weight:700;color:{col};margin-top:18px;text-align:center">{tag}</p></div>')
    return f'<div style="display:flex;gap:34px;align-items:flex-start">{"".join(cols)}</div>'


def deck():
    D = data()
    gp, af = _polys("gap"), _polys("after")
    S = []
    S.append(dict(kind="cover", notes=notes("cover")))
    S.append(dict(claim="Agenda (unused)",
                  main=rows_list([("The challenge", "What we design and how it is scored"),
                                  ("How we approached it", "Pouring water on a landscape, and what each evaluation costs"),
                                  ("What we submitted", "13th of 110, and where we lost"),
                                  ("After the deadline", "A faster solver and a coarse-first search"),
                                  ("Tools for coding agents", "So they can check their own experiments")]),
                  notes="First the challenge, so we're all on the same page. Then how we approached it, what we submitted, and where we lost. "
                        "After that, what we did after the deadline, and the tools we built so coding agents can do this kind of research themselves. "
                        "And at the end an open question."))
    # 1 the challenge
    S.append(dict(anim="challenge-knobs", claim="Design a detector that hears black holes farther away", cite="Klimesch et al., Learn2Design 2026 (2026) · Krenn, Drori &amp; Adhikari, Phys. Rev. X (2025)",
                  context="The quieter the detector, the farther away it hears black holes merge. Our baseline is Voyager, a proposed LIGO upgrade. No mirror may carry more than 3.5 MW.",
                  big="≈ 200", biglabel="settings per design, tuned on ten new grids for four hours each", caption="",
                  notes="The task is to design the optics of a gravitational-wave detector. So lasers, mirrors, beamsplitters, and arms that are "
                        "kilometres long. The quieter the detector, the farther away we can hear two black holes merge. Each design has about "
                        "two hundred settings. For each mirror that's how much light it reflects, where exactly it sits and how heavy it is, plus "
                        "the arm lengths, the laser power and how strongly the squeezers squeeze the light. Together they give one noise curve. "
                        "The rules: our method gets ten grids it has never seen, four hours each on one GPU, the mean loss decides, and no "
                        "mirror may carry more than 3.5 megawatts."))
    S.append(dict(anim="challenge-curve", claim="The loss says how much quieter we are than Voyager", cite="Voyager: Adhikari et al., Class. Quantum Grav. 37 (2020)",
                  context="We check 50 frequencies and average the gap on a log scale. 0 is as good as Voyager, −1 is ten times quieter.", big="", caption="",
                  notes="So how do we get that number? We look at 50 frequencies, from 20 hertz to 5 kilohertz. At each one we check how much "
                        "quieter we are than Voyager, on a log scale, and then we take the average. Zero means as good as Voyager, minus one "
                        "means ten times quieter everywhere. This design gets minus 0.78, on a grid our method had never seen before."))
    S.append(dict(claim="Backup · Ten new grids, four hours each, and the average loss decides",
                  main=facts([("≈ 200", "settings per design, like mirror reflectivity, position and mass, arm lengths, laser power and squeezing"),
                              ("3 × 3", "grid of beamsplitters and circulators, with lasers, squeezers and detectors around it"),
                              ("4 h", "per grid on one H100, and the method sees each grid for the first time"),
                              ("3.5 MW", "is the most light any mirror may carry")]),
                  notes="The rules. Each design sits on a three by three grid of beamsplitters and circulators, and lasers, squeezers and "
                        "detectors sit around the edge. We tune about two hundred continuous settings. For each mirror that's how much light "
                        "it reflects, where exactly it sits and how heavy it is. On top come the arm lengths, the laser power, and how strongly "
                        "the squeezers squeeze the light, which can lower the quantum noise. The method then gets ten grids it has never seen, "
                        "four hours each on one GPU, and the mean loss decides. And no mirror may carry more than 3.5 megawatts."))
    # 2 how we approached it
    S.append(dict(claim="Backup · Our first idea was to pour water over the loss landscape",
                  context="The loss is the height over the 200 settings. Water flows downhill on its own and collects at the lowest points. But to simulate it, we need the loss everywhere the water goes.",
                  main=_water_svg(), caption="",
                  notes="We come from 3D modelling and game engines, so we looked at this as a landscape. Every combination of the 200 settings "
                        "is a point, and the loss is its height. We want the deepest point. So our first idea was a physics approach, like a "
                        "water solver in a game. Pour water over the whole landscape and let gravity do the work, because water flows to the "
                        "lowest points on its own. The catch is the cost. To simulate the water we need the loss at every point it touches. "
                        "We don't even need the slope there, just the height, but at a huge number of points. So the real question became how "
                        "we get those heights cheaply. One answer was a coarse version of the landscape, and we'll get back to that later."))
    S.append(dict(claim="Why not just compute every point?",
                  main=facts([("10<sup>200</sup>", "combinations, even if each setting could only take 10 values"),
                              ("≈ 110,000", "evaluations in each official four-hour run, and every evaluation is a full simulation of the detector")], col=440),
                  notes="So why not compute every point and take the best one? Because there are way too many. Even if every setting could only "
                        "take ten values, that's ten to the two hundred combinations. In four hours on one H100 our submitted method made about "
                        "two hundred thousand evaluations, and each evaluation is a full simulation of the detector. So that's the bottleneck, how many "
                        "evaluations we can afford. And random guesses don't help either. The good valleys are so narrow that a random tuning lands in "
                        "one about once in 180,000 tries, and a deep design needs about fifty of them at the same time."))
    S.append(dict(anim="search-balls", claim="The search has two jobs, finding a valley and getting to its bottom",
                  context="Adam gets to the bottom of a valley quickly. Finding the right valley is what costs the evaluations.",
                  caption="",
                  notes="So the search has two jobs. First find a good valley, then get to its bottom. The second part is the easier one. The "
                        "gradient tells us which way is downhill for all 200 settings at once, and Adam, the optimiser we use, rolls down like "
                        "a ball with momentum. The first part is the hard one, because each ball only finds the valley it starts in. During "
                        "the challenge we learned that this global search is where the evaluations should go."))
    S.append(dict(anim="locks-steps", claim="And the deep valleys are extremely narrow",
                  context="Light only builds up in an arm when each round trip fits the wave, like pushing a swing in rhythm. Our deep designs are even pickier: move one mirror by about 3 picometres and the design is worse than Voyager.",
                  big="≈ 80 %", biglabel="of the tunings in our deep designs sit on a lock",
                  caption="One of our deepest designs. We moved its most sensitive mirror along the beam and kept everything else fixed. 360° is one wavelength.",
                  notes="Adam is good at rolling to the bottom of a valley. The hard part is finding the valley, and this is why. We take one of our deepest designs and move a single mirror along the beam, "
                        "nothing else. We don't tilt it, we move it. The design only beats Voyager inside a window of two thousandths of a "
                        "degree, where 360 degrees is one wavelength. That's about six picometres, way smaller than an atom. Why so narrow? "
                        "The light bounces back and forth in the arm, and the laser adds a bit on every pass. Like pushing a swing, it only "
                        "builds up if every push is in rhythm, so every round trip has to fit the wave exactly. Move any mirror on that path "
                        "a tiny bit and the build-up collapses. That's what we call a lock. And it's not one special mirror. "
                        "About 80 percent of the tunings in our deep designs sit right on a lock like this. A random ball basically never "
                        "lands in there."))
    S.append(dict(claim="Everything we did is about getting more out of each evaluation",
                  context="Almost all of the four hours goes into simulations. So the question is how to get more out of each one.",
                  main=rows_list([("Start in the right valleys", "Copy settings from designs we already solved"),
                                  ("Explore many valleys at once", "219 starts share one GPU, and the weak ones stop early"),
                                  ("Make each evaluation faster", "A new solver with 13× more evaluations per GPU-hour"),
                                  ("Make each evaluation cheaper", "Coarse first, so 10 frequencies instead of 50")]),
                  notes="This is the map for the rest of the talk. It's like profiling a frame in a game engine and asking where the milliseconds "
                        "go. Here almost all of the four hours goes into simulations. So there are four things we can do. Start where the "
                        "valleys already are. Explore many of them at once and drop the weak ones early. Make each evaluation faster. And make each "
                        "evaluation cheaper. The first two are what we submitted, the last two came after the deadline."))
    # 3 submitted method
    S.append(dict(claim="Our submitted method in six steps",
                  context="Start from designs that already work, try many of them briefly, then give the whole GPU to the best one.",
                  main=_steps_table(),
                  notes="Here's the submitted method from start to end. Before the run we have a library of solved designs. When a new grid "
                        "comes in, we copy those designs onto it, and that gives us 219 starts. A quick tournament of short Adam runs keeps "
                        "the best 16. They go downhill side by side on the GPU. From 80 minutes the best two get the whole GPU, and from three "
                        "hours the best one runs next to a copy with a decaying step size. Let's go through it step by step."))
    S.append(dict(claim="Backup · Most layouts also count in their three rotations",
                  context="During the challenge we kept the designs our runs found. Turning a layout by 90° gives one more donor, since each part keeps its settings.",
                  big="278", biglabel="designs from 75 earlier grids, 800 library entries with rotations",
                  main=_rotations_svg(), caption="",
                  notes="Step one happens before the run. During the challenge we kept the designs our runs found. By the deadline "
                        "that was 278 designs from 75 different grids. Then there's a simple trick. We turn most layouts by 90, 180 and 270 "
                        "degrees. Every part keeps its settings, only the whole setup turns, so one design gives up to four donors. "
                        "That's 800 library entries for any new grid."))
    S.append(dict(anim="approach-transfer", claim="Steps 1 and 2 copy earlier designs onto the new grid",
                  context="We kept 278 designs from 75 earlier grids, most also turned by 90°, 180° and 270°. On a new grid, wherever the same part sits in the same place, we copy its settings.",
                  big="219", biglabel="starts, the 203 most promising donors plus 16 random ones", caption="",
                  notes="Steps one and two. During the challenge we kept every good design our runs found, 278 designs from 75 different grids. "
                        "We also turn each layout by 90, 180 and 270 degrees. Every part keeps its settings, so that gives about 800 donors. "
                        "When the new grid arrives, for every donor we copy the settings of each part that matches, so the same "
                        "part in the same place, shown in red. Parts that don't match start from default values. It's like dropping finished "
                        "tiles into the same slots on a new map. A tuning doesn't depend on the arm length, so a copied mirror usually lands "
                        "right back on its lock. We keep up to 203 copied starts and add 16 random ones as a control. That's 219 starts in total."))
    S.append(dict(claim="Step 3 is a tournament of short Adam runs", cite="Successive halving: Jamieson &amp; Talwalkar (2016) · Adam: Kingma &amp; Ba (2015)",
                  context="All 219 starts get 20 Adam steps. The best 96 get 30 more, the best 32 another 40, then 16 copies go on. The random starts are kept through the screening as a control. At 80 minutes the best 2 take over, at 3 hours the best 1.",
                  big="≈ 8,500", biglabel="evaluations in the screening, before any run gets real compute",
                  main=_tournament_svg(), caption="",
                  notes="Step three is a tournament, successive halving if you know the term. All 219 starts get 20 Adam steps. The best 96 get "
                        "30 more, then the best 32 get another 40, and we're left with 16. In every run we checked, all 16 survivors were "
                        "copied designs. The random starts never made it. That's why the method works: a copied design brings its locks along, "
                        "so it starts inside a deep valley and Adam only has to go downhill. A random start misses the locks and has "
                        "nothing to follow."))
    S.append(dict(claim="Backup · In step 4, a team that stalls swaps its worst runs for new copies",
                  context="The 16 survivors run as two teams of 8 on the same GPU. When a team stops improving, its worst three runs make room for three new library designs.",
                  big="3 of 8", biglabel="runs in a team get replaced by new library copies with some noise added",
                  main=_swap_svg(), caption="",
                  notes="Step four. The 16 survivors run side by side as two teams of eight. If the best run of team A hasn't improved for about "
                        "twelve minutes, its three worst runs get dropped and three new designs from the library take their place. We pick "
                        "library designs that are different from the runs still going and add a bit of noise, so they land somewhere new. So "
                        "these are fresh copies from the library, no random starts. Team B swaps on a fixed schedule, at 77 minutes, and again "
                        "at 125 if nothing is committed yet. Once we commit, usually at 80 minutes, the swapping stops."))
    S.append(dict(anim="rounds-columns", claim="In steps 4 to 6 the compute follows the best runs",
                  context="The 16 share one GPU, and a team that stops improving swaps its worst three runs for new library designs. From 80 minutes, once a run beats Voyager, the best one or two get all of it, from 3 hours the best run and a copy of it.",
                  big="", caption="The whole run uses one GPU. Each column shows how it’s shared at that point.",
                  notes="Steps four to six. The 16 survivors run side by side, batched on the one GPU, as two teams of eight. And they "
                        "swap: if a team stops improving for about twelve minutes, its three worst runs are replaced by new designs from the "
                        "library, with a bit of noise so they land somewhere new. From 80 minutes, once a run beats Voyager and stays under the power limit, the best two get the whole GPU. From "
                        "three hours the best run keeps going, and next to it runs an exact copy whose step size slowly shrinks, so it settles "
                        "into the bottom of the valley. Whichever one is better at the end is our answer."))
    S.append(dict(claim="Backup · It worked because copied starts begin on the locks",
                  context="And because we try many copies before committing, we don’t bet on one valley too early.",
                  main=f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:40px">'
                       + box("A copied start", ["its tunings land on their locks", "it starts inside a deep valley", "Adam only has to go downhill"], hot=True)
                       + box("A random start", ["its tunings miss the locks", "there’s nothing nearby to follow", "it starts far above the copies"]) + "</div>",
                  caption="Putting random starts onto their locks closes 68% of their gap to copied starts (20 grids, 95% CI 60 to 76%).",
                  notes="So why did this work at all? Think back to the locks. Our deepest design has 47 tunings on a lock, the "
                        "sharpest a few picometres wide. A copied design brings most of its locks along, so it starts inside a deep valley and Adam only has "
                        "to go downhill. A random start misses the locks, and there's nothing nearby Adam could follow. And because we try "
                        "many copies before committing, we don't bet everything on one valley too early."))
    # 4 physics
    S.append(dict(claim="Deep designs run two arms at the power limit",
                  context="The drawing isn’t to scale. Most straight lines are 4 km arms, and the thicker a line, the more light it carries.",
                  big="3.5 MW", biglabel="in two arms here. All 20 deep designs we checked run two or more arms above 3 MW.",
                  main=f'<div style="display:flex;gap:56px;align-items:center"><div style="flex:none;width:600px;height:600px">{_uifo_svg()}</div>'
                       f'<div style="display:flex;flex-direction:column;gap:40px">'
                       f'<div><p style="font-size:36px;font-weight:700;color:{INK}">Two arms at 3.5 MW</p><p>about 120 W of laser light builds up to the limit</p></div>'
                       f'<div><p style="font-size:36px;font-weight:700;color:{INK}">10 g mirrors at 0.8 MW</p><p>the light pushes them, and that boosts the signal</p></div></div></div>',
                  notes="So what does a deep design actually do? This is the same design as at the start, drawn the way the organisers draw "
                        "detectors. It's not to scale. Eleven of these straight lines are four kilometre arms, and the width shows how much "
                        "light each one carries. Two things make it work. First, the two thickest arms sit right at the 3.5 megawatt limit. "
                        "The lasers only put in about 120 watts, and the light builds up from there, so these designs push right up against "
                        "the limit. Second, a pair of tiny ten gram mirrors carry almost a megawatt. The light pushes them around, and that "
                        "boosts the detector's response to the signal much more than the noise. If we make those mirrors heavy, every design "
                        "gets a lot worse."))
    S.append(dict(claim="Backup · Officially we came 13th of 110",
                  context="On average we beat Voyager, and every run was still improving when the four hours ran out.",
                  big="−0.418", biglabel="was our mean loss. The leaders got to about −0.9.",
                  main=runs_chart(TA, D, 1040, 620), caption="Our ten runs in the final round and their mean.",
                  notes="The official result. We came 13th of 110 teams with a mean loss of minus 0.42, so better than Voyager on average. Every "
                        "run was still improving at the end, so time was a limit. But the leaders got to about minus 0.9."))
    S.append(dict(claim="We came 13th of 110, and we fell behind in the first 15 minutes",
                  context="On average we beat Voyager, and every run was still improving at the end. But after 15 minutes 2nd and 3rd place were already close to their final loss, and we were still at +0.33.",
                  big="−0.418", biglabel="was our mean loss after four hours. The leaders got to about −0.9.",
                  main=time_chart([(gp[0], "#C4C8CF", 5, ""), (gp[1], "#C4C8CF", 5, ""), (gp[2], "#374151", 6, ""), (gp[3], R, 8, "")],
                                  [(1000, 490, "asuka, wzyfromhust", LIGHT, 600, "end"), (430, 410, "seament (1st)", "#374151", 600, "start"),
                                   (500, 250, "us", R, 700, "middle")]),
                  caption="Mean of the ten official runs. The shaded band is the first 15 minutes.",
                  notes="Officially we came 13th of 110 teams, with a mean loss of minus 0.42, so better than Voyager on average, and every run "
                        "was still improving at the end. But the leaders got to about minus 0.9. Once the official curves came out we could "
                        "compare over time, and this is where we lost. After 15 minutes the leaders "
                        "were already near minus 0.87, and we were still worse than Voyager. After that we only close the gap slowly. So they "
                        "find deep valleys very early, and their global search is better than ours. The official checkpoints before four "
                        "hours are upper bounds, for them and for us."))
    S.append(dict(claim="The screening used up our first 11 to 20 minutes",
                  context="The screening takes about 8,500 evaluations. That was 11 minutes in our H100 reruns, and about 19 in the official runs, which were slower. So we had to find valleys earlier, and because the leaders also ended deeper, look wider.",
                  main=_early_svg(),
                  caption="Screening took 622 to 705 s in our ten H100 reruns at 13.5 evaluations/s. The official runs made 7.6/s, so roughly 18 to 21 min (estimate, the official logs are hidden). +0.33 and −0.86 are official.",
                  notes="So why did we lose those first fifteen minutes? Look at where the time went. The screening needs about 8,500 evaluations, and "
                        "with the challenge's simulator we get about 13 evaluations per second. That's eleven minutes before any run gets real "
                        "compute, and by then the leaders were already near minus 0.87. So it's the bottleneck again, the cost of an evaluation. "
                        "We took two things from this. We had to find valleys earlier, with a faster search and better use of our donors. "
                        "And the leaders didn't just start faster, they also ended deeper, so we had to look wider too. That's what we "
                        "worked on after the deadline."))
    S.append(dict(claim="Backup · So we had to find valleys earlier and look wider",
                  main=rows_list([("Find the valleys earlier", "The screening took our first 11 to 20 minutes, exactly where the others pulled ahead. So the global search, and how we use the donors, had to get faster."),
                                  ("Look wider", "The leaders also ended deeper, so we never found valleys as deep as theirs. We had to explore more of the landscape early on.")]),
                  notes="So what did we take from the official results? Two things. The first is timing. Our screening took the first eleven "
                        "minutes, and that's exactly where the others pulled ahead. So we had to get faster at finding valleys, with a better "
                        "global search and better use of our donors. The second is depth. The leaders didn't just start faster, they also ended "
                        "deeper. So we never found valleys as deep as theirs, and we had to explore more of the landscape early on to make "
                        "sure we cover them. That's what we worked on after the deadline."))
    # 4 after the deadline
    S.append(dict(claim="After the deadline we built a solver that gets 13× more evaluations",
                  context="Same physics as Differometor, the challenge’s simulator, and the losses agree to 1e-4. More evaluations per second means more valleys tried in the same four hours.",
                  big="13×", biglabel="more evaluations in our reruns, 2.6 million in four hours instead of 200,000",
                  main=f'<div style="display:flex;align-items:center;gap:56px">{speed_chart(TA, D, 700, 600)}<div><p style="font-size:80px;font-weight:700;color:{R};line-height:1">−0.58</p>'
                       f'<p style="margin-top:12px">from −0.42 with the same method, and better on all ten grids</p></div></div>',
                  caption="Ten Round-3 grids, four hours each, same method, seeds and GPU, run by us. On the ten final-round grids: −0.42 to −0.55, better on 8.",
                  notes="Everything from here on is after the deadline, on our own GPUs. Back to the bottleneck, every evaluation is a simulation. So "
                        "we wrote a solver for the same physics as Differometor, the challenge's simulator. It agrees to one part in ten "
                        "thousand and gets thirteen times more evaluations, about 2.6 million in four hours instead of 200,000. With nothing "
                        "else changed, our submitted method goes from minus 0.42 to minus 0.58, better on all ten grids. It also needs far less "
                        "memory, 35 megabytes per gradient instead of 756, and that matters to us: it lowers the hardware you need to do "
                        "this kind of research. Nice, but the leaders are still deeper early on. So speed alone doesn't do it, we needed a "
                        "better global search."))
    S.append(dict(claim="Our solver is faster and lighter than existing libraries", cite="Differometor: Klimesch et al. (2026) · Finesse 3 (2025)",
                  context="Same physics, but built to compile small and batch well on a GPU. Finesse has no automatic gradients, so it uses finite differences.",
                  big="44×", biglabel="faster gradients than Differometor, geometric mean over 10 setups on CPU",
                  main=_bench_table(),
                  caption="Losses agree with Finesse to 2e-7 or better. CPU: Xeon Gold 5220, median of 5 runs. GPU: A100 64 GB.",
                  notes="A quick look at the solver itself, next to Differometor, the challenge's library, and Finesse, the standard tool in the "
                        "field. On the challenge's three by three grid on an A100, one gradient takes about 10 milliseconds instead of 200. We "
                        "can batch around 190 designs per second, where Differometor manages 10 and runs out of memory with bigger batches. On "
                        "a CPU, a gradient for aLIGO takes 2 milliseconds instead of 43, and over a second with Finesse, because it has no "
                        "automatic gradients. It also needs way less memory, 35 megabytes per gradient instead of 756. And it agrees with "
                        "Finesse to about fifteen digits."))
    S.append(dict(anim="lowpoly-points", claim="Like a low poly model, the rough loss costs a fifth",
                  context="Like a game model with fewer faces, we measure each design’s noise at 10 frequencies instead of 50. An evaluation costs a fifth, and the ranking barely changes.",
                  big="≥ 0.99", biglabel="rank agreement between the rough and the full loss",
                  caption="Noise curve of one of our designs, with the 3D analogy on the left.",
                  notes="Here our 3D and game engine background helped. Games render far away objects in low poly, with fewer faces, and it still "
                        "looks right. We did the same with the noise curve and measured it at 10 points instead of 50. That costs a fifth, and "
                        "it ranks designs almost exactly like the full curve, with a rank correlation of at least 0.99. So in the same time we "
                        "can look at five times more designs, explore more valleys, and only check the best ones in full detail. And it works. "
                        "With the same solver and GPUs, after 30 minutes coarse first is 0.12 deeper on all ten official grids, and 0.22 on "
                        "ten grids neither method had seen. At four hours the lead shrinks, so it helps exactly where we lost, early on."))
    S.append(dict(claim="We search with the rough loss and check deep valleys with the full one",
                  context="The search runs on the loss at 10 frequencies, with a full step now and then. Once a run sits in a deep valley, where small differences matter, we check it on all 50.",
                  big="0.12", biglabel="deeper than the submitted method when both run 30 minutes, on all ten grids, same solver",
                  main=_search_fig(),
                  caption="Schematic. The mesh shows how precisely we measure the loss, not how many points we visit. ×: stopped and restarted next to the best.",
                  notes=""))
    S.append(dict(claim="Backup · Coarse first gets deeper in the first 30 minutes",
                  context="Cheaper evaluations let us explore more valleys, and then Adam refines the best ones.",
                  big="0.12", biglabel="deeper after 30 minutes, on all ten grids",
                  main=bars([(None, "ten official grids", 0, ""), ("Coarse first", "", -0.56, R), ("Submitted method", "", -0.44, LIGHT),
                             (None, "ten grids neither method had seen", 0, ""), ("Coarse first", "", -0.63, R), ("Submitted method", "", -0.40, LIGHT)]),
                  caption="Mean loss after 30 minutes, same grids, seeds, solver and GPUs. Held out: deeper on 9 of 10. By four hours the lead shrinks to 0.08, within noise.",
                  notes="And it works. Same solver, same GPUs, same grids, only the method changes. After 30 minutes coarse first is 0.12 deeper "
                        "on all ten official grids, and 0.22 deeper on nine of ten grids neither method had seen. At four hours the lead shrinks, so "
                        "its strength is getting deep early, which is exactly where we lost."))
    S.append(dict(claim="Backup · We tried many more ideas, and they’re all in the repo",
                  context="Each line adds resonance completion and one more change to coarse first, run for four hours on ten grids. Further left is better, the grey band is rerun noise.",
                  main=svg_of("tried2").replace("Gain over our Dec 1 method", "Gain over coarse first"),
                  caption="The best ones start every tuning right on its lock and pass more designs to the full grid.",
                  notes="On top of that we tried a lot of variants, each for four hours on all ten grids. Most of them stay inside the rerun noise, "
                        "the grey band. The ones that help put every mirror right on its lock before the search starts, and hand more designs "
                        "to the full-detail phase. And every one of these, with its lineage and raw results, goes public with the code."))
    S.append(dict(claim="With all of this we would place fifth",
                  context="That’s the faster solver, coarse first, and every tuning starting on its lock. It’s not apples to apples, since the leaders would probably gain from the solver too.",
                  big="5th", biglabel="is where −0.74 after four hours would place",
                  main=time_chart([(af[0], "#C4C8CF", 5, ""), (af[1], "#C4C8CF", 5, ""), (af[2], "#374151", 6, ""), (af[3], R, 5, 'opacity="0.25"'),
                                   (af[5], R, 9, "")],
                                  [(1020, 540, "leaders", "#374151", 600, "start"), (1020, 474, "now: −0.74", R, 700, "start"),
                                   (750, 268, "submitted", R, 400, "start")], vw=1440, w=1100, h=640),
                  caption="Mean of eight repeats of the ten grids on our GPUs, two library versions. No full loss before about 50 min, so the line starts at 1 h. The leaders and our submitted runs are from the official results.",
                  notes="On top of coarse first we tried a lot of variants. The one that helped most writes every tuning onto its lock before the "
                        "search starts. So if we put it all together, the faster solver, the coarse-first search, and every tuning starting "
                        "on its lock, we get "
                        "to minus 0.74 at four hours, averaged over eight repeat runs. Every single one of those runs would place fifth. It "
                        "also holds on 95 grids it never saw, with a median of minus 0.72. But it's not apples to apples. The leaders would "
                        "probably gain from a faster solver too, and they're still about 0.2 deeper."))
    # 5 tools for agents
    S.append(dict(claim="Left alone, a coding agent can lock in on its first good idea",
                  context="We gave one agent 20 rounds to write a better search method. From round 5 on, every proposal built on its own earlier schedule.",
                  big="12 of 20", biglabel="rounds went to one family in this run, and 10 of 14 families were never tried. A repeat run tried 6.",
                  main=_krenn_svg(),
                  caption="",
                  notes="We relied a lot on coding agents in this challenge, also to learn the physics. In the first weeks with Claude Code and "
                        "Codex we noticed they box themselves in: an early decision turns into a rule, and they stop exploring things the "
                        "challenge would allow. This slide measures that. When we let an agent improve our method round after round, it "
                        "locked in early. In this run one agent spent 12 of its 20 rounds on the same family, screening races, and from round five on it "
                        "only tuned its own earlier schedule. Ten of the fourteen families we had listed, like generative models, surrogates "
                        "or physics-built starts, it never touched. When we handed it a different family each round, it covered twelve. But "
                        "the wider search didn't find a better mechanism either, so breadth alone isn't enough. The agent also has to see "
                        "whether a new idea reaches a new valley or only polishes the old one. And that's what the tool measures."))
    S.append(dict(claim="Backup · How lab sits between the agent and the GPUs",
                  context="Claude Code and Codex are already good harnesses. Our tool lets them measure noise and valleys, and pick up any earlier run with a different idea.",
                  main=box("Agent harness", ["Claude Code, Codex or any other. It reads papers, proposes ideas and decides."])
                       + arrow("plain commands", "short verdicts")
                       + box("lab, our command-line tool", ["idea tree · run · score · basins · atlas · review"], hot=True)
                       + arrow("runs with the exact code version", "every evaluation logged")
                       + box("GPU clusters", ["A100 and H100"]),
                  notes="We're into auto-research, so we asked ourselves whether we should build our own agent harness. We decided against it. "
                        "Harnesses like Claude Code or Codex are already good. What they're missing is a way to see what's going on. So we "
                        "built a command line tool, lab, that any harness can drive. It runs methods on our GPU clusters, logs every "
                        "evaluation, keeps the tree of ideas, and lets an agent go back to any point in a lineage and continue with a "
                        "different idea. And it gives back short verdicts instead of raw numbers."))
    tbl = [("lab score", "Is the gain real?", "Runs a control next to the idea and compares the difference with rerun noise, about 0.04 to 0.07 per grid at 5 min."),
           ("lab score --at", "Does it last?", "Scores the same runs at any point in time. 21 of 30 screened agent ideas led at 5 min, and none at 20."),
           ("lab basins", "New valley or polish?", "Compares where the light flows in two final designs. Same route means same valley."),
           ("lab atlas", "How many valleys are there?", "Groups 698 finished designs on 70 grids by their light route. That’s about 7.5 valleys per grid so far, and most were found only once."),
           ("lab review", "Is the agent stuck?", "Warns when an agent chases noise or keeps polishing the same idea.")]
    S.append(dict(claim="We gave existing agent harnesses a way to measure",
                  context="Claude Code and Codex are already good harnesses. Our command-line tool, lab, runs the experiments and answers the questions agents kept getting wrong.",
                  main='<table style="border-collapse:collapse;width:100%">' + "".join(
                      f'<tr style="border-top:2px solid {INK if i == 0 else RULE}"><td style="padding:20px 24px 20px 0;font-family:JetBrains Mono,monospace;font-weight:600;font-size:28px;color:{R};white-space:nowrap;vertical-align:top">{a}</td>'
                      f'<td style="padding:20px 24px 20px 0;font-size:30px;font-weight:600;color:{INK};vertical-align:top;width:300px">{b}</td>'
                      f'<td style="padding:20px 0;font-size:29px;color:{MID};vertical-align:top">{c}</td></tr>' for i, (a, b, c) in enumerate(tbl)) + "</table>",
                  notes="So should we build our own agent harness? We decided against it. Claude Code or Codex are already good, what they're "
                        "missing is a way to see what's going on. So we built a command line tool, lab, that any harness can drive. It runs "
                        "methods on our GPUs, logs every evaluation, and lets an agent continue any earlier run with a different idea. "
                        "Each command answers one question the agents kept getting wrong. Is the gain real? lab score runs a control next to the "
                        "idea and compares the difference with rerun noise. Does it last? Most agent ideas that led at five minutes were gone "
                        "by twenty. Is it a new valley or just polish? basins compares where the light flows in the two final designs. How "
                        "many valleys are there? The atlas groups all finished designs by their light route. That's about seven or eight "
                        "valleys per grid, and most of them were found only once. And review warns when an agent gets stuck on one idea."))
    S.append(dict(claim="Backup · What agents find depends on the brief",
                  context="Each agent had 10 rounds and saw a table of its earlier attempts and their scores. Agents told the goal and given our code kept the coarse global search. With a neutral brief they never used it.",
                  main=bars([(None, "best of 10 rounds, mean loss at 30 min on ten new grids", 0, ""),
                             ("Global-goal brief", "with our code", -0.61, R), ("Physics brief", "with our code", -0.60, R), ("Building-blocks brief", "our code as stages", -0.59, R),
                             ("Neutral brief", "no code", -0.30, LIGHT), ("Control", "submitted method, our solver", -0.40, LIGHT), ("Starting code", "unmodified", -0.63, INK)], width=540),
                  caption="One run per brief, before we built the lab tool. Each round was a fresh model call with that table.",
                  notes="Before we built the tool, we tested how much the brief matters. Four agents, ten rounds each. Every round "
                        "the agent saw a table of all its earlier attempts with their scores and wrote a new method. We took each agent's best "
                        "round and tested it on ten new grids. With the goal explained and our code in hand, they kept the coarse global "
                        "search and reached about −0.6. With a neutral brief they never used it and stayed at −0.3. But none of them beat the "
                        "code they started from. Each round was a fresh call that only had the table, without the tool and without a "
                        "persistent session. That's one reason we built the tool and moved to persistent agents."))
    S.append(dict(claim="What do the leaders find that we don’t?",
                  context="We can’t see their designs, only their score on each grid. We get less deep on grids with few circulators, but first place is deep on every grid.",
                  main=svg_of("leaders").replace('width="760" height="470"', 'width="900" height="556"', 1)
                       + f'<p style="font-size:30px;margin-top:16px"><span style="color:{R}">●</span> our best run of all &nbsp;&nbsp; ○ first place, official run</p>'
                       + f'<p style="font-size:40px;line-height:1.3;color:{INK};font-weight:600;margin-top:20px">Our guess is that they found designs '
                         f'<span style="color:{R}">that work with few circulators.</span></p>',
                  notes="And that leaves the question we'd most like to discuss. We've never seen the leaders' designs, only their score per grid. "
                        "Each pair of dots is one grid, placed by how many circulator cells it has. Our depth depends on that. With few "
                        "circulators we lose the most, while first place is deep on every grid. More polishing and more donors didn't close "
                        "the gap. So our guess is they found a family of designs that works without circulators. If you have ideas, come "
                        "talk to us."))
    S.append(dict(claim="We publish the whole research lineage, dead ends included",
                  context="Agents answer questions about a project much better from the full research artifact than from the paper alone. So every idea, run and verdict is in the repo, tied to the code version behind it.",
                  main=facts([("161", "experiments and ideas, the newest 74 in 13 method families with parent, hypothesis and scored runs"),
                              ("52", "dead ends, each with the reason it was rejected"),
                              ("3,000+", "run results with the code version and the raw loss curve"),
                              ("19", "papers, each linked to the ideas it inspired")], col=300),
                  caption="Code, raw results and dead ends go public after the embargo, with an AGENTS.md entry point for coding agents.",
                  cite="Liu et al., The Last Human-Written Paper: Agent-Native Research Artifacts, arXiv:2604.24658 (2026)",
                  notes="One more thing we care about is reproducibility. A recent paper on agent-native research artifacts found that agents "
                        "answer questions about a project much better when the failed explorations are published too. So we publish the "
                        "whole lineage. 161 experiments and ideas across 13 method families, each with its parent, its hypothesis and its "
                        "verdict. 52 of them are dead ends, and each says why it failed. Over 3,000 run results, each tied to the exact code "
                        "version, and 71 papers linked to the ideas they inspired. There's an AGENTS.md at the top, so a coding agent can "
                        "open the repo, find where we are, and pick up any branch."))
    S.append(dict(claim="Three things to take home", context="Sebastian Böhler · University of Tübingen",
                  main=rows_list([("Good designs sit in very narrow locks", "So start from designs that already work, because the gap opens in the first minutes."),
                                  ("The bottleneck is global search", "Adam gets to the bottom of a valley well. What counts is finding a deep valley early, and the leaders still find deeper ones."),
                                  ("Agents need ways to check themselves", "So they notice when a gain is only noise, when they keep polishing the same valley, or when they stopped exploring.")])
                       + f'<p style="font-size:30px;margin-top:36px">Code, raw results and dead ends go public after the embargo: github.com/SebastianBoehler/Learn2Design-2026-research</p>',
                  notes="Three things to take home. First, good designs sit in very narrow locks, so start from designs that already work, because "
                        "the race is decided early. Second, the bottleneck is global search. Adam gets to the bottom of a valley well. A faster "
                        "solver helps because it gives more evaluations in the first minutes, so the search can try more valleys. But the leaders "
                        "still find deeper valleys than we do, and that's where we want to push next. Third, agents need a way to check "
                        "themselves, so they notice when a gain is only noise, when they keep polishing the same idea, or when they've stopped "
                        "exploring. Everything, including the dead ends, goes public after the embargo. Thanks!"))
    # backup
    S.append(dict(claim="Backup · Which method families the agents tried",
                  context="Each dot is one round. The top agent chose freely, the bottom one was handed a family each round.",
                  main=_ideaspace_svg(),
                  caption="Two development grids, same model, task and budget. Families labelled blind from each method’s code.",
                  notes="If someone asks for the details behind the idea map: here is every round of both agents, placed by method family."))
    S.append(dict(claim="Backup · How narrow are the locks?",
                  context="Light only builds up in an arm when each round trip fits a whole number of wavelengths. That resonance is about 100 pm wide, but the design beats Voyager only within a window about 6 pm wide.",
                  big="≈ 30,000×", biglabel="build-up in the design on slide 12: about 120 W of laser light becomes 3.5 MW",
                  main=_lock_physics_svg(), caption="360° of tuning moves a mirror by one wavelength (1,064 nm).",
                  notes="If someone asks about the locks: the build-up is the same physics as pushing a swing. Push in rhythm and it "
                        "swings higher and higher. In an arm the light bounces between two mirrors, and each round trip only adds to the "
                        "light already there if the arm length fits a whole number of wavelengths. In the design on slide 12, about 120 watts "
                        "from the lasers build up to 3.5 megawatts, roughly thirty thousand times more. That resonance is about 100 picometres "
                        "wide at half height. But the design only beats Voyager within a window of about 6 picometres, where the light in the "
                        "arm has barely dropped. What makes it that sharp we haven't measured. Our guess is the response of the light mirrors, "
                        "which changes fast with the detuning. And it's a position along the beam, not an angle: the simulator doesn't tilt mirrors."))
    S.append(dict(claim="Backup · What if we make the light mirrors heavy?",
                  context="We set only the 3 to 8 lightest mirrors of each design to 200 kg. Every design gets much worse. Making all the other mirrors heavy changes much less, at most +0.4.",
                  big="≥ +1.4", biglabel="worse loss on every one of the ten designs",
                  main=svg_of("carries").replace('width="760" height="470"', 'width="1000" height="618"', 1),
                  caption="Red: only the lightest mirrors made heavy. Grey: all other mirrors made heavy. Our polished design for each of the ten Round-4 grids.",
                  notes="This backs up the physics slide. We took our polished design for each Round-4 grid and made only their few lightest mirrors heavy, "
                        "200 kilograms. Every design got worse by 1.4 to 3.2, the red bars. Doing the same to all the other mirrors matters "
                        "much less, the grey bars. Why? Light pushes on a mirror. A ten-gram mirror with almost a megawatt on it actually moves, "
                        "and that motion boosts the detector's response to the signal. A heavy mirror doesn't move, so the boost is gone."))
    return _order(S)


MAIN = ["cover", "Design a detector", "The loss says", "Why not just compute", "And the deep valleys",
        "Everything we did", "Our submitted method", "Steps 1 and 2", "Step 3 is", "In steps 4 to 6", "Deep designs run",
        "We came 13th", "The screening used", "After the deadline", "Our solver is faster", "Like a low poly", "We search with the rough",
        "With all of this",
        "Left alone", "We gave existing", "What do the leaders", "We publish the whole", "Three things"]


from talk_notes import NOTES  # noqa: E402


def _order(S):
    """Main talk in MAIN order, then every 'Backup ·' slide; slides matching neither (agenda, two jobs) are dropped."""
    key = lambda x: x.get("claim") or "cover"
    main = []
    for m in MAIN:
        hit = [x for x in S if key(x).startswith(m)]
        assert len(hit) == 1, (m, len(hit))
        hit[0]["notes"] = NOTES[m]
        main += hit
    return main  # Dec 10: backup slides and the water slide left out of the deck (sources kept below)
