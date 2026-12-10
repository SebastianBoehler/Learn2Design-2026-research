"""Round 2: light-mode sidebar variants (claim + one number in a side panel, evidence large on white).

One layout function, five configs (E-I) that differ in panel tint, side, divider, fonts and a part rail.
"""
from kit import FUNNEL, lock_chart, runs_chart, speed_chart
from styles_light import AGENDA, SUB, TA, TB, TITLE

PARTS = ["Task", "Submission", "After", "Microscope", "Physics"]
INTER = "Inter, Arial, sans-serif"
SERIF = "'Source Serif 4', Georgia, serif"
SANS = "'Source Sans 3', Arial, sans-serif"

VARIANTS = [
    dict(key="E", name="Grey panel", side="L", w=680, sbg="#F3F4F6", edge="none", hf=INTER, bf=INTER, hw=700, T=TA, rail=False,
         note="D’s sidebar in light grey; Inter throughout"),
    dict(key="F", name="Poster rule", side="L", w=680, sbg="#FFFFFF", edge="3px solid #A51E37", hf=SERIF, bf=SANS, hw=600, T=TB, rail=False,
         num=True, note="White panel split by the poster’s red rule; poster fonts, numbered by part"),
    dict(key="G", name="Rail + tint", side="L", w=680, sbg="#FBF3F4", edge="none", hf=INTER, bf=INTER, hw=700, T=TA, rail=True,
         note="Pale red panel with a five-part progress rail at the top"),
    dict(key="H", name="Figure first", side="R", w=640, sbg="#F5F5F2", edge="none", hf=INTER, bf=INTER, hw=700, T=TA, rail=False,
         note="Panel on the right: the eye lands on the figure, then the claim"),
    dict(key="I", name="Inset card", side="L", w=660, sbg="#F3F4F6", edge="none", hf=SERIF, bf=SANS, hw=600, T=TB, rail=True, card=True,
         note="Panel as a floating card with rounded corners; serif claim, rail of parts"),
]


def css(v):
    card = "margin:40px 0 40px 40px;border-radius:16px;" if v.get("card") else ""
    if v.get("card") and v["side"] == "R":
        card = "margin:40px 40px 40px 0;border-radius:16px;"
    edge = f"border-{'right' if v['side'] == 'L' else 'left'}:{v['edge']};"
    return f"""
section{{background:#fff;color:#111827;font-family:{v['bf']};display:flex;flex-direction:{'row' if v['side'] == 'L' else 'row-reverse'};padding:0}}
section::after{{content:attr(data-n);position:absolute;{'right' if v['side'] == 'L' else 'left'}:96px;bottom:52px;font-size:28px;color:#9CA3AF}}
.S{{width:{v['w']}px;flex:none;background:{v['sbg']};{edge}{card}padding:{96 if v.get('card') else 112}px 72px 88px 88px;display:flex;flex-direction:column;gap:32px}}
.S h2{{font-family:{v['hf']};font-size:60px;font-weight:{v['hw']};line-height:1.1;letter-spacing:{'-1.5px' if v['hf'] == INTER else '0'};margin:0;color:#111827}}
.S h2 b{{color:#A51E37;font-weight:{v['hw']};margin-right:18px}}
.S p{{font-size:32px;line-height:1.4;color:#4B5563;margin:0}}
.S .big{{font-family:{v['hf']};font-size:104px;font-weight:{v['hw']};letter-spacing:{'-3px' if v['hf'] == INTER else '0'};line-height:1;color:#A51E37;margin:auto 0 0}}
.M{{flex:1;padding:112px 96px 120px 88px;display:flex;flex-direction:column;justify-content:center;gap:28px;min-width:0}}
.M p{{font-size:30px;line-height:1.4;color:#4B5563;margin:0}}
.rail{{display:flex;gap:8px;margin-bottom:8px}}.rail i{{flex:1;height:6px;background:#E5C9CE;border-radius:3px}}.rail i.on{{background:#A51E37}}
.rl{{font-size:28px;color:#A51E37;font-weight:600;margin-top:-20px}}
h1{{font-family:{v['hf']};font-size:120px;font-weight:{v['hw']};letter-spacing:{'-3px' if v['hf'] == INTER else '-1px'};line-height:1.02;margin:0}}
"""


def panel(v, part, claim, sub="", big="", bigsub=""):
    rail = ""
    if v["rail"] and part:
        rail = '<div class="rail">' + "".join(f'<i class="{"on" if i == part - 1 else ""}"></i>' for i in range(5)) + "</div>"
        rail += f'<p class="rl">{part} · {PARTS[part - 1]}</p>'
    num = f"<b>{part}</b>" if v.get("num") and part else ""
    out = f'<div class="S">{rail}<h2>{num}{claim}</h2>'
    out += f"<p>{sub}</p>" if sub else ""
    out += f'<p class="big">{big}</p><p>{bigsub}</p>' if big else ""
    return out + "</div>"


def slides(v, D):
    T, s = v["T"], []
    s.append(("Cover", f"""<section data-n=""><div class="S" style="justify-content:flex-end">
<p style="color:#111827;font-weight:600">Sebastian Böhler</p><p>University of Tübingen</p><p style="margin-top:24px">Learn2Design 2026<br>NeurIPS Sydney · 11 Dec</p></div>
<div class="M"><h1>{TITLE}</h1><p style="font-size:40px;line-height:1.3;color:#111827;max-width:1050px">{SUB}</p></div></section>"""))
    rows = "".join(f'<div style="display:flex;align-items:baseline;gap:36px;padding:22px 0;border-top:2px solid {"#111827" if i == 0 else "#E5E7EB"}">'
                   f'<p style="font-family:{v["hf"]};font-size:52px;font-weight:{v["hw"]};color:#A51E37;width:48px">{i + 1}</p>'
                   f'<div><p style="font-size:38px;color:#111827;font-weight:600;font-family:{v["hf"]}">{a}</p><p>{b}</p></div></div>' for i, (a, b) in enumerate(AGENDA))
    s.append(("Agenda", f'<section data-n="2">{panel(v, 0, "Five parts, fundamentals first", "Everything shown is public: code, raw results and the dead ends.")}'
                        f'<div class="M" style="gap:0">{rows}</div></section>'))
    s.append(("Explainer", f"""<section data-n="5">{panel(v, 1, "A resonance lock is two thousandths of a degree wide", "Move one tuning by 0.01° and the loss climbs by up to +6.",
              "83 %", "of 6,636 tunings in 125 deep designs sit within 0.01° of a lock")}
<div class="M">{lock_chart(T, D, 1000, 600)}<p>Our deepest 4-h run, official Round-4 case 1; one tuning moved, all else fixed.</p></div></section>"""))
    s.append(("Result", f"""<section data-n="9">{panel(v, 2, "Official result: 13th of 110", "Ten hidden topologies, H100, four hours each.", "−0.418",
              "mean loss; the leaders reach about −0.9")}<div class="M">{runs_chart(T, D, 1040, 640)}</div></section>"""))
    s.append(("Evidence", f"""<section data-n="14">{panel(v, 3, "Faster solver: better runs, not the leaders’ depth", "Same method, seeds and H100.", "13×",
              "fewer GPU-hours. Speed is not what we were missing.")}
<div class="M" style="flex-direction:row;align-items:center;gap:48px">{speed_chart(T, D, 720, 600)}
<div style="display:flex;flex-direction:column;gap:12px"><p style="font-family:{v['hf']};font-size:80px;font-weight:{v['hw']};color:#A51E37;line-height:1">−0.58</p>
<p>from −0.42, better on all ten topologies</p></div></div></section>"""))
    bars = "".join(f'<div style="display:grid;grid-template-columns:150px 1fr;align-items:center;column-gap:28px">'
                   f'<p style="font-family:{v["hf"]};font-size:52px;font-weight:{v["hw"]};color:{"#A51E37" if i == 5 else "#111827"};text-align:right">{n}</p>'
                   f'<div><div style="width:{max(14, 760 * (x / 278) ** 0.5):.0f}px;height:28px;background:{"#A51E37" if i == 5 else "#9CA3AF" if i == 0 else "#D1D5DB"};border-radius:3px"></div>'
                   f'<p style="margin-top:6px">{t}</p></div></div>' for i, (x, n, t) in enumerate(FUNNEL))
    s.append(("Process", f"""<section data-n="8">{panel(v, 2, "Our submitted method: 219 starts, one result",
              "Breadth first, then depth: screen many transplanted starts, spend the budget on the survivors.")}<div class="M" style="gap:18px">{bars}</div></section>"""))
    s.append(("Statement", f"""<section data-n="27">{panel(v, 5, "Open question", "Our deepest runs track how many circulator cells a grid has; first place does not.")}
<div class="M"><p style="font-family:{v['hf']};font-size:76px;line-height:1.15;color:#111827;font-weight:{v['hw']};letter-spacing:{'-1.5px' if v['hf'] == INTER else '0'}">
The family that closes the gap must work on <span style="color:#A51E37">plain-beamsplitter cells.</span></p>
<p style="font-size:36px;margin-top:24px">More search, more polish and deeper donors have not produced it.</p></div></section>"""))
    return s
