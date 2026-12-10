"""Directions A (Swiss grid) and B (Poster serif) for the style boards."""
from kit import FUNNEL, lock_chart, runs_chart, speed_chart

AGENDA = [("The task, and why it is hard", "a detector, its loss, and resonance locks"),
          ("Our submission", "donor transfer, breadth to depth, 13th of 110"),
          ("After the deadline", "fast solver, coarse-first, resonance completion, new donors"),
          ("A microscope for agents", "instruments any agent harness can drive"),
          ("Physics of deep designs", "what carries the depth, and the open question")]
TITLE = "Where the gap opens"
SUB = "What a fast exact simulator, a library of solved designs and many failed ideas taught us about designing gravitational-wave detectors"
WHO = "Sebastian Böhler · University of Tübingen"
EVENT = "Learn2Design 2026 · NeurIPS Sydney · 11 December"

# ---------------------------------------------------------------- A: Swiss grid
TA = dict(bg="#FFFFFF", ink="#111827", mid="#6B7280", light="#9CA3AF", grid="#E5E7EB", zero="#C4C8CF", acc="#A51E37",
          font="Inter, Arial, sans-serif", num="Inter, Arial, sans-serif", fs=28)
CSS_A = """
section{background:#fff;color:#111827;font-family:Inter,Arial,sans-serif;padding:120px 128px 150px;display:grid;
 grid-template-columns:repeat(12,1fr);column-gap:32px;align-content:start}
section::after{content:attr(data-n);position:absolute;right:128px;bottom:60px;font-size:28px;color:#9CA3AF;font-variant-numeric:tabular-nums}
section::before{content:attr(data-part);position:absolute;left:128px;bottom:60px;font-size:28px;color:#9CA3AF}
h1{font-size:132px;font-weight:600;letter-spacing:-4px;line-height:1;margin:0}
h2{grid-column:1/-1;font-size:64px;font-weight:600;letter-spacing:-1.6px;line-height:1.08;margin:0 0 72px;max-width:1500px}
p{font-size:32px;line-height:1.42;color:#4B5563;margin:0}
.k{font-size:30px;color:#9CA3AF;font-variant-numeric:tabular-nums;font-weight:600}
.pt{border-top:2px solid #111827;padding-top:24px;display:flex;flex-direction:column;gap:12px}
.pt.hot{border-color:#A51E37}
.big{font-size:96px;font-weight:600;letter-spacing:-3px;line-height:1;color:#111827;font-variant-numeric:tabular-nums}
.hot .big{color:#A51E37}
.so{position:absolute;left:128px;bottom:130px;font-size:36px;color:#111827;font-weight:600;border-left:6px solid #A51E37;padding-left:24px}
"""


def swiss(D):
    s = []
    s.append(("Cover", f"""<section data-n="" data-part="">
<div style="grid-column:1/-1;margin-top:150px"><h1>{TITLE}</h1></div>
<p style="grid-column:1/9;margin-top:56px;font-size:40px;color:#111827;line-height:1.3">{SUB}</p>
<div style="grid-column:1/-1;margin-top:120px;border-top:2px solid #111827;padding-top:28px;display:flex;justify-content:space-between">
<p style="color:#111827;font-weight:600">{WHO}</p><p>{EVENT}</p></div></section>"""))
    rows = "".join(f'<div class="pt" style="grid-column:span 12;flex-direction:row;gap:0;padding:26px 0;{"border-color:#E5E7EB" if i else ""}">'
                   f'<p class="k" style="width:150px;color:#A51E37">0{i + 1}</p><p style="width:720px;color:#111827;font-weight:600;font-size:38px">{a}</p>'
                   f'<p style="font-size:32px">{b}</p></div>' for i, (a, b) in enumerate(AGENDA))
    s.append(("Agenda", f'<section data-n="2" data-part="Overview"><h2>Five parts, fundamentals first</h2>{rows}</section>'))
    s.append(("Explainer", f"""<section data-n="5" data-part="1 · The task">
<h2>A resonance lock is two thousandths of a degree wide</h2>
<div style="grid-column:1/8">{lock_chart(TA, D, 980, 580)}</div>
<div style="grid-column:9/13;display:flex;flex-direction:column;gap:48px">
<div class="pt hot"><p class="big">83 %</p><p>of 6,636 tunings in 125 deep designs sit within 0.01° of a lock</p></div>
<div class="pt"><p class="big">+6</p><p>loss from moving one tuning by 0.01°</p></div></div></section>"""))
    s.append(("Result", f"""<section data-n="9" data-part="2 · Our submission">
<h2>Official result: 13th of 110, mean loss −0.418</h2>
<div style="grid-column:1/9">{runs_chart(TA, D, 1100, 560)}</div>
<div style="grid-column:10/13;display:flex;flex-direction:column;gap:40px">
<div class="pt"><p class="k">ten hidden topologies</p><p>H100, four hours each; every run still improving at the end</p></div>
<div class="pt"><p class="k">the leaders</p><p>about −0.9: twice our depth</p></div></div></section>"""))
    s.append(("Evidence", f"""<section data-n="14" data-part="3 · After the deadline">
<h2>Faster solver: better runs, not the leaders’ depth</h2>
<div style="grid-column:1/7">{speed_chart(TA, D, 800, 580)}</div>
<div style="grid-column:8/13;display:flex;flex-direction:column;gap:44px">
<div class="pt hot"><p class="big">−0.42 → −0.58</p><p>better on all ten topologies</p></div>
<div class="pt"><p class="big">13×</p><p>fewer GPU-hours for the same competition</p></div></div>
<p class="so">Speed is not what we were missing.</p></section>"""))
    mx = 278
    cols = "".join(f'<div style="grid-column:span 2;display:flex;flex-direction:column;justify-content:flex-end;gap:16px;height:560px">'
                   f'<div style="height:{max(10, 380 * (v / mx) ** 0.5):.0f}px;background:{"#A51E37" if i == 5 else "#D1D5DB"}"></div>'
                   f'<p class="big" style="font-size:72px;{"color:#A51E37" if i == 5 else ""}">{n}</p><p style="font-size:30px">{w}</p></div>'
                   for i, (v, n, w) in enumerate(FUNNEL))
    s.append(("Process", f'<section data-n="8" data-part="2 · Our submission"><h2>Our submitted method: 219 starts, one result</h2>{cols}</section>'))
    s.append(("Statement", f"""<section data-n="27" data-part="5 · Physics">
<p style="grid-column:1/11;margin-top:150px;font-size:76px;line-height:1.15;color:#111827;font-weight:600;letter-spacing:-1.5px">
The family that closes the gap must work on <span style="color:#A51E37">plain-beamsplitter cells.</span></p>
<p style="grid-column:1/9;margin-top:56px;font-size:36px">More search, more polish and deeper donors have not produced it.</p></section>"""))
    return s


# ---------------------------------------------------------------- B: Poster serif
TB = dict(TA, font="'Source Sans 3', Arial, sans-serif", num="'Source Sans 3', Arial, sans-serif", mid="#6B7280", band=0.07)
CSS_B = """
section{background:#fff;color:#1F2937;font-family:'Source Sans 3',Arial,sans-serif;padding:96px 120px 140px;display:flex;flex-direction:column}
section::after{content:attr(data-n);position:absolute;right:120px;bottom:56px;font-size:28px;color:#9CA3AF}
section::before{content:'Learn2Design 2026 · University of Tübingen';position:absolute;left:120px;bottom:56px;font-size:28px;color:#9CA3AF}
.hd{display:flex;align-items:baseline;gap:28px;border-bottom:3px solid #A51E37;padding-bottom:22px;margin-bottom:56px}
.hd b{font-family:'Source Serif 4',Georgia,serif;font-size:72px;color:#A51E37;font-weight:600}
h1{font-family:'Source Serif 4',Georgia,serif;font-size:128px;font-weight:600;line-height:1.02;letter-spacing:-2px;margin:0;color:#111827}
h2{font-family:'Source Serif 4',Georgia,serif;font-size:64px;font-weight:600;line-height:1.1;margin:0;color:#111827}
p{font-size:32px;line-height:1.42;margin:0;color:#374151}
.pan{font-size:30px;color:#374151;margin-bottom:12px}.pan i{font-style:normal;font-weight:700;margin-right:10px}
.cap{font-size:28px;color:#4B5563;line-height:1.4}.cap b{color:#111827}
.big{font-family:'Source Serif 4',Georgia,serif;font-size:96px;font-weight:600;line-height:1;color:#A51E37}
.box{background:#F3F4F6;padding:36px 40px;display:flex;flex-direction:column;gap:14px}
.num{display:inline-flex;width:52px;height:52px;border-radius:50%;background:#A51E37;color:#fff;font-weight:700;font-size:30px;align-items:center;justify-content:center}
"""


def hd(n, t):
    return f'<div class="hd"><b>{n}</b><h2>{t}</h2></div>'


def poster(D):
    s = []
    s.append(("Cover", f"""<section data-n="" style="justify-content:center">
<h1>{TITLE}</h1><p style="font-size:44px;margin-top:40px;width:1500px;color:#111827">{SUB}</p>
<div style="margin-top:72px;border-top:3px solid #A51E37;padding-top:28px;font-size:36px"><b style="color:#111827">Sebastian Böhler</b>
<span style="color:#6B7280"> · University of Tübingen  |  Learn2Design 2026 · NeurIPS Sydney</span></div></section>"""))
    rows = "".join(f'<div style="display:flex;align-items:baseline;gap:28px;padding:22px 0;border-bottom:1px solid #E5E7EB">'
                   f'<b style="font-family:\'Source Serif 4\',serif;font-size:56px;color:#A51E37;width:60px">{i + 1}</b>'
                   f'<p style="font-family:\'Source Serif 4\',serif;font-size:44px;color:#111827;width:760px">{a}</p><p>{b}</p></div>'
                   for i, (a, b) in enumerate(AGENDA))
    s.append(("Agenda", f'<section data-n="2"><div class="hd"><h2>Five parts, fundamentals first</h2></div>{rows}</section>'))
    s.append(("Explainer", f"""<section data-n="5">{hd(1, "A resonance lock is two thousandths of a degree wide")}
<div style="display:flex;gap:72px"><div><p class="pan"><i>a</i>Loss along one tuning, all else fixed</p>{lock_chart(TB, D, 940, 560)}</div>
<div style="display:flex;flex-direction:column;gap:36px;width:640px;padding-top:56px"><div class="box"><p class="big">83 %</p>
<p>of 6,636 tunings in 125 deep designs sit within 0.01° of a lock.</p></div>
<p class="cap"><b>Figure 1.</b> Our deepest 4-h run on official Round-4 case 1 (loss −0.79). Moving one tuning by 0.01° costs up to +6.</p></div></div></section>"""))
    s.append(("Result", f"""<section data-n="9">{hd(2, "Official result: 13th of 110, mean loss −0.418")}
<div style="display:flex;gap:64px"><div><p class="pan"><i>a</i>Ten official runs, best feasible loss</p>{runs_chart(TB, D, 1080, 560)}</div>
<div style="width:520px;padding-top:56px;display:flex;flex-direction:column;gap:28px"><p class="cap"><b>Figure 2.</b> Ten hidden Round-4 topologies, H100, 4 h.
Grey: each run; red: their mean. Every run is still improving at the deadline.</p>
<p style="font-size:34px;color:#111827"><span style="color:#A51E37">■</span> The leaders reach about −0.9.</p></div></div></section>"""))
    s.append(("Evidence", f"""<section data-n="14">{hd(3, "Faster solver: better runs, not the leaders’ depth")}
<div style="display:flex;gap:72px"><div><p class="pan"><i>a</i>Loss at 4 h, paired per topology</p>{speed_chart(TB, D, 760, 560)}</div>
<div style="display:flex;flex-direction:column;gap:32px;flex:1;padding-top:56px">
<div class="box"><p class="big">−0.42 → −0.58</p><p>better on all ten Round-3 topologies</p></div>
<div class="box" style="background:#fff;border:2px solid #E5E7EB"><p class="big" style="color:#111827">13×</p><p>fewer GPU-hours than the reference simulator</p></div>
<p class="cap"><b>Figure 3.</b> Same method, seeds and H100; not the official evaluation.</p></div></div></section>"""))
    st = "".join(f'<div style="flex:1;display:flex;flex-direction:column;gap:16px"><div style="display:flex;gap:16px;align-items:center">'
                 f'<span class="num" style="{"" if i in (0, 5) else "background:#9CA3AF"}">{i + 1}</span></div>'
                 f'<div style="height:{max(10, 360 * (v / 278) ** 0.5):.0f}px;margin-top:{360 - max(10, 360 * (v / 278) ** 0.5):.0f}px;background:{"#A51E37" if i == 5 else "#E9A6A1" if i == 0 else "#D1D5DB"}"></div>'
                 f'<p class="big" style="font-size:72px;color:{"#A51E37" if i == 5 else "#111827"}">{n}</p><p>{w}</p></div>' for i, (v, n, w) in enumerate(FUNNEL))
    s.append(("Process", f'<section data-n="8">{hd(2, "Our submitted method: 219 starts, one result")}<div style="display:flex;gap:40px">{st}</div></section>'))
    s.append(("Statement", f"""<section data-n="27">{hd(5, "Open question")}
<p style="font-family:'Source Serif 4',serif;font-size:76px;line-height:1.18;color:#111827;width:1560px;margin-top:40px">
The family that closes the gap must work on <span style="color:#A51E37">plain-beamsplitter cells</span>.</p>
<p style="margin-top:48px;font-size:36px;width:1400px">More search, more polish and deeper donors have not produced it.</p></section>"""))
    return s
