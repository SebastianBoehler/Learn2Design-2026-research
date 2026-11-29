import json, math, pathlib, sys
V = pathlib.Path(sys.argv[1]) / 'project'
R, INK, MID, LIGHT, RULE, PALE = '#A51E37', '#111827', '#4B5563', '#9CA3AF', '#E5E7EB', '#C4C8CF'
slides = {}
def S(id, tag, body, notes, cls=''):
    slides[id] = f'<section id="{id}"{(" class=%s" % chr(34)+cls+chr(34)) if cls else ""}>\n<p class="tag">{tag}</p>\n{body}\n<aside>{notes}</aside>\n</section>\n'
def lab(x, y, text, w=None, color=MID, size=24, bold=False, align='left'):
    ws = f' width:{w}px;' if w else ''
    b = ' font-weight:600;' if bold else ''
    return f'<p style="position:absolute; left:{x}px; top:{y}px;{ws} font-size:{size}px; color:{color};{b} text-align:{align}; white-space:nowrap;">{text}</p>'

# ---------- Title A/B/C
S('titleA', 'Title · A  minimal', '<div style="margin:auto 0;"><h1>Where the gap opens</h1><p class="lead" style="margin-top:28px; width:1300px;">Lessons from designing gravitational-wave detectors with a library of solved designs and a fast exact simulator</p><p style="margin-top:56px; color:#111827;">Sebastian Böhler · University of Tübingen</p></div>', 'Plain typographic title.')
curve = 'M0,120 C100,120 140,300 220,300 S330,140 420,150 S520,380 600,380 S720,160 800,170 S900,470 980,470 S1100,180 1180,190 S1300,330 1380,330 S1520,140 1600,140'
balls = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x,y,r,c in [(90,128,14,PALE),(420,138,14,PALE),(800,158,14,PALE),(1180,178,14,PALE),(1520,150,14,PALE),(220,286,16,LIGHT),(1380,316,16,LIGHT),(600,366,18,LIGHT),(980,452,22,R)])
S('titleB', 'Title · B  landscape', f'<div><h1>Where the gap opens</h1><p class="lead" style="margin-top:24px;">Sebastian Böhler · University of Tübingen</p></div>\n<svg aria-label="A loss landscape with many valleys; one red ball rests in the deepest valley" width="1600" height="500" viewBox="0 0 1600 500" style="margin-top:auto;"><path d="{curve}" fill="none" stroke="{LIGHT}" stroke-width="5"/>{balls}</svg>', 'Title with the landscape picture as a visual hook; the red ball is the idea of the talk.')
S('titleC', 'Title · C  statement', '<div style="margin:auto 0;"><p class="huge" style="color:#A51E37;">15 min</p><h1 style="margin-top:24px; width:1500px;">is where the gap to the leaders opens</h1><p style="margin-top:56px; color:#111827;">Where the gap opens · Sebastian Böhler · University of Tübingen</p></div>', 'Opens with the main finding as a statement.')

# ---------- Funnel A: tree / bracket
W, H = 1664, 600
dots = []
for i in range(219):
    c, r = i % 12, i // 12
    dots.append(f'<circle cx="{20 + c*22}" cy="{100 + r*22}" r="7" fill="{PALE}"/>')
ys16 = [60 + k*32 for k in range(16)]
lines = []
for k, y in enumerate(ys16):
    lines.append(f'<line x1="300" y1="{100 + (k*13 % 19)*22}" x2="620" y2="{y}" stroke="{RULE}" stroke-width="2"/>')
for k, y in enumerate(ys16):
    t = 210 if k < 8 else 410
    lines.append(f'<line x1="620" y1="{y}" x2="1000" y2="{t}" stroke="{PALE}" stroke-width="3"/>')
lines += [f'<line x1="1000" y1="210" x2="1360" y2="310" stroke="{MID}" stroke-width="5"/>', f'<line x1="1000" y1="410" x2="1360" y2="310" stroke="{LIGHT}" stroke-width="4" stroke-dasharray="10 8"/>']
n16 = ''.join(f'<circle cx="620" cy="{y}" r="11" fill="{LIGHT}"/>' for y in ys16)
svg = f'<svg aria-label="A selection tree: 219 starting designs fan into 16 survivors of screening, which converge to 2 runs at the commit and to 1 final result" width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="position:absolute; left:0; top:0;">{"".join(lines)}{"".join(dots)}{n16}<circle cx="1000" cy="210" r="18" fill="{MID}"/><circle cx="1000" cy="410" r="18" fill="{LIGHT}"/><circle cx="1360" cy="310" r="26" fill="{R}"/></svg>'
labels = lab(20, 540, '219 starts', size=30, color=INK, bold=True) + lab(560, 580, '16 after screening', size=30, color=INK, bold=True) + lab(930, 470, '2 at commit · 33 %', size=30, color=INK, bold=True) + lab(1400, 290, '1 result · 75 %', size=30, color=R, bold=True)
S('funnelA', 'Method · A  selection tree', f'<h2>From 219 starting designs to one result</h2>\n<div style="position:relative; width:{W}px; height:640px;">{svg}{labels}</div>', 'Selection tree: every starting design is a dot; screening keeps 16, the commit keeps two branches, the final phase keeps one.')

# ---------- Funnel B: run timeline (band narrows over the budget)
def X(p): return 60 + p * 1500
segs = [(0, .07, 380, PALE, '219 starts, screening'), (.07, .33, 170, LIGHT, '16 parallel runs'), (.33, .75, 70, MID, '2 runs'), (.75, 1.0, 34, R, '1 + decaying copy')]
rects = ''.join(f'<rect x="{X(a):.0f}" y="{250 - h/2:.0f}" width="{X(b)-X(a):.0f}" height="{h}" fill="{c}"/>' for a,b,h,c,_ in segs)
ticks = ''.join(f'<line x1="{X(p):.0f}" y1="20" x2="{X(p):.0f}" y2="480" stroke="{RULE}" stroke-width="2" stroke-dasharray="6 6"/>' for p in (0.07, .33, .75))
svg = f'<svg aria-label="The four-hour budget as a band that narrows: 219 starts during screening, 16 parallel runs until 33 percent, 2 runs until 75 percent, then one run with a decaying copy" width="1664" height="500" viewBox="0 0 1664 500" style="position:absolute; left:0; top:0;">{ticks}{rects}</svg>'
lb = lab(60, 510, '0 %', color=LIGHT) + lab(X(.07)-20, 510, '7 %', color=LIGHT) + lab(X(.33)-24, 510, '33 %', color=LIGHT) + lab(X(.75)-24, 510, '75 %', color=LIGHT) + lab(X(1)-60, 510, '100 %', color=LIGHT)
lb += lab(70, 30, '219', size=44, color=INK, bold=True) + lab(X(.07)+12, 120, '16 runs', size=36, color=INK, bold=True) + lab(X(.33)+12, 170, '2 runs', size=36, color=INK, bold=True) + lab(X(.75)+12, 150, '1 result', size=36, color=R, bold=True)
S('funnelB', 'Method · B  over the 4 h budget', f'<h2>The search narrows as the budget runs out</h2>\n<div style="position:relative; width:1664px; height:560px;">{svg}{lb}</div>', 'Band height is the number of candidates alive at each moment of the four-hour run.')

# ---------- Funnel C: vertical funnel
rows = [(1400, '219', 'starting designs: library plus random'), (1000, '16', 'survive screening by successive halving'), (560, '2', 'kept at the commit, from 33 %'), (240, '1', 'final result, from 75 %')]
blocks = ''.join(f'<div class="pop" style="--i:{i}; align-self:center; width:{w}px; padding:18px 0; background:{[PALE,LIGHT,MID,R][i]}; display:flex; justify-content:center; align-items:center; gap:24px;"><p style="font-size:48px; font-weight:600; color:{INK if i<2 else "#FFFFFF"};">{n}</p>' + (f'<p style="font-size:28px; color:{INK if i<2 else "#FFFFFF"};">{t}</p>' if w > 500 else '') + '</div>' for i,(w,n,t) in enumerate(rows))
S('funnelC', 'Method · C  funnel', f'<h2>From 219 starting designs to one result</h2>\n<div style="display:flex; flex-direction:column; gap:14px;">{blocks}<p class="cap" style="align-self:center; margin-top:8px;">bottom: one result from the best run and its decaying-step copy</p></div>', 'Classic funnel; widths not to scale.')

# ---------- Timeline A: decision tree
x0, x1 = 120, 1600
def dx(day): return x0 + (x1 - x0) * day / 121   # day 0 = 1 Aug
trunk = [(0, 'Adam baseline'), (40, 'public recipe as incumbent'), (66, 'library pipeline'), (75, 'commit'), (76, 'final')]
tl = []
pts = [(dx(d), 300) for d,_ in trunk]
tl.append(f'<polyline points="{" ".join(f"{x:.0f},{y}" for x,y in pts)}" fill="none" stroke="{R}" stroke-width="8"/>')
branches = [(5, 42, -190, 'resets and archives'), (19, 50, 110, 'learned priors'), (40, 66, -110, 'incumbent variants'), (55, 65, 190, 'CMA-ES, evolution'), (61, 68, -190, 'quasi-Newton')]
for k,(s,e,sgn,_) in enumerate(branches):
    y = 300 + sgn
    xs, xe = dx(s), dx(e)
    tl.append(f'<path d="M{xs:.0f},300 C{xs+40:.0f},300 {xs+40:.0f},{y} {xs+90:.0f},{y} L{xe:.0f},{y}" fill="none" stroke="{PALE}" stroke-width="6"/>')
    tl.append(f'<path d="M{xe-12:.0f},{y-12} L{xe+12:.0f},{y+12} M{xe-12:.0f},{y+12} L{xe+12:.0f},{y-12}" stroke="{LIGHT}" stroke-width="5"/>')
tl.append(f'<path d="M{dx(76):.0f},300 C{dx(76)+40:.0f},300 {dx(76)+40:.0f},420 {dx(76)+90:.0f},420 L{dx(121):.0f},420" fill="none" stroke="{R}" stroke-width="6" opacity="0.5"/>')
tl.append(''.join(f'<circle cx="{dx(d):.0f}" cy="300" r="12" fill="{R}"/>' for d,_ in trunk))
svg = f'<svg aria-label="Decision tree of our search strategies from August to November: a red trunk of kept decisions with grey side branches that were cut, marked with crosses" width="1664" height="600" viewBox="0 0 1664 600" style="position:absolute; left:0; top:0;">{"".join(tl)}</svg>'
L = ''
for k,(s,e,sgn,t) in enumerate(branches):
    y = 300 + sgn
    L += lab(int(dx(s))+96, y - 44, t, color=MID)
L += lab(int(dx(0))-20, 320, 'Adam', color=R, bold=True) + lab(int(dx(40))-40, 320, 'incumbent', color=R, bold=True) + lab(int(dx(66))-80, 320, 'library', color=R, bold=True) + lab(int(dx(76))+10, 250, 'final', color=R, bold=True) + lab(int(dx(76))+100, 380, 'fast solver, start studies', color=R)
L += lab(int(dx(0)), 560, 'Aug', color=LIGHT) + lab(int(dx(31)), 560, 'Sep', color=LIGHT) + lab(int(dx(61)), 560, 'Oct', color=LIGHT) + lab(int(dx(92)), 560, 'Nov', color=LIGHT)
S('timeA', 'Strategies · A  decision tree', f'<h2>Which search strategies we cut, and when</h2>\n<div style="position:relative; width:1664px; height:600px;">{svg}{L}</div>', 'Red trunk: decisions we kept. Grey branches: strategies we tried and cut. Lane start and end dates in August and September are approximate.')

# ---------- Timeline B: vertical list
items = [('Aug', 'Adam with resets and archives', 'cut 12 Sep'), ('Aug–Sep', 'learned priors and surrogates', 'cut, failed held-out checks'), ('10 Sep – 6 Oct', 'variants of one incumbent', 'cut, effects below noise'), ('late Sep', 'CMA-ES and evolution proposals', 'cut, lost paired tests'), ('early Oct', 'quasi-Newton and basin portfolios', 'cut'), ('7–15 Oct', 'library, commit, decaying copy', 'kept · final submission'), ('after 16 Oct', 'exact fast solver, start studies', 'kept')]
rowsh = ''
for d, what, out in items:
    kept = out.startswith('kept')
    rowsh += f'<div style="display:flex; align-items:center; gap:32px; padding:14px 0; border-top:2px solid {RULE};"><p style="width:260px; font-size:28px; color:{LIGHT};">{d}</p><div style="width:20px; height:20px; border-radius:10px; background:{R if kept else PALE};"></div><p style="width:760px; font-size:32px; color:{INK};">{what}</p><p style="font-size:28px; color:{R if kept else LIGHT};">{out}</p></div>'
S('timeB', 'Strategies · B  log', f'<h2>Which search strategies we cut, and when</h2>\n<div style="display:flex; flex-direction:column;">{rowsh}</div>', 'Research log as a list; red dots are what we kept.')

# ---------- Gap A: dot plot by checkpoint
def gx(v): return 260 + (0.4 - v) / 1.4 * 1300
data = {'15 min': (0.334, -0.042, -0.872, -0.855), '60 min': (-0.178, -0.783, -0.908, -0.899), '4 h': (-0.418, -0.935, -0.915, -0.904)}
g = [f'<line x1="{gx(v):.0f}" y1="10" x2="{gx(v):.0f}" y2="470" stroke="{RULE}" stroke-width="2"/>' for v in (0.0, -0.5, -1.0)]
GL = ''
for i,(k,(us,se,a,w)) in enumerate(data.items()):
    y = 80 + i*160
    g.append(f'<line x1="{gx(us):.0f}" y1="{y}" x2="{gx(min(se,a,w)):.0f}" y2="{y}" stroke="{RULE}" stroke-width="6"/>')
    g.append(f'<circle cx="{gx(a):.0f}" cy="{y}" r="16" fill="{PALE}"/><circle cx="{gx(w):.0f}" cy="{y}" r="16" fill="{PALE}"/><circle cx="{gx(se):.0f}" cy="{y}" r="18" fill="{MID}"/><circle cx="{gx(us):.0f}" cy="{y}" r="20" fill="{R}"/>')
    GL += lab(0, y - 22, k, size=34, color=INK, bold=True)
GL += lab(int(gx(0))-8, 480, '0', color=LIGHT) + lab(int(gx(-0.5))-30, 480, '−0.5', color=LIGHT) + lab(int(gx(-1.0))-30, 480, '−1.0', color=LIGHT) + lab(1440, 0, '← worse · better →', color=LIGHT)
svg = f'<svg aria-label="Dot plot of mean best loss at 15 minutes, 60 minutes and 4 hours: us in red, seament in dark grey, asuka and wzyfromhust in light grey; the leaders are far to the right already at 15 minutes" width="1664" height="480" viewBox="0 0 1664 480" style="position:absolute; left:0; top:0;">{"".join(g)}</svg>'
leg = '<div style="display:flex; gap:48px;"><p style="color:#A51E37;"><b>● us</b></p><p style="color:#4B5563;"><b>● seament</b> (1st)</p><p style="color:#9CA3AF;"><b>● asuka, wzyfromhust</b></p></div>'
S('gapA', 'Gap · A  dot plot', f'<h2>The gap opens in the first 15 minutes</h2>\n<div style="position:relative; width:1664px; height:530px;">{svg}{GL}</div>\n{leg}', 'Each row is a checkpoint; dots are team means over the ten final-round runs.')

# ---------- Gap B: big numbers
S('gapB', 'Gap · B  big numbers', '<h2>After 15 minutes</h2>\n<div class="cols" style="align-items:flex-end; gap:120px;"><div class="col"><p class="huge" style="color:#A51E37;">+0.33</p><p class="lead">us</p></div><div class="col"><p class="huge" style="color:#9CA3AF;">−0.87</p><p class="lead">the two teams that led from the start</p></div></div>\n<p>Mean best loss over the ten final-round runs; lower is better. After four hours: us −0.42, leaders −0.90 to −0.93.</p>', 'One contrast, two numbers.')

# ---------- Gap C: line chart (current), kept as reference
pts = {'us': [(62.5,26.4),(125,180.8),(250,231.2),(500,281.2),(750,298.8),(1000,327.2)], 'se': [(62.5,176.8),(125,346),(250,473.2),(500,528),(750,532),(1000,534)], 'a': [(62.5,508.8),(125,517.6),(250,523.2),(500,524.8),(750,525.2),(1000,526)]}
pl = lambda p: ' '.join(f'{x},{y}' for x,y in p)
svg = f'<svg aria-label="Mean best loss against minutes: us red from +0.33 to −0.42, seament dark grey from −0.04 to −0.93, the other leaders light grey near −0.9 throughout" width="1000" height="560" viewBox="0 0 1000 560" style="position:absolute; left:80px; top:0;"><rect x="0" y="0" width="62.5" height="560" fill="{R}" opacity="0.12"/><line x1="0" y1="160" x2="1000" y2="160" stroke="{RULE}" stroke-width="2"/><polyline points="{pl(pts["a"])}" fill="none" stroke="{PALE}" stroke-width="5"/><polyline points="{pl(pts["se"])}" fill="none" stroke="{MID}" stroke-width="6"/><polyline points="{pl(pts["us"])}" fill="none" stroke="{R}" stroke-width="8"/></svg>'
L = lab(0, 144, '0', color=LIGHT) + lab(0, 544, '−1.0', color=LIGHT) + lab(80, 580, '15 min', color=LIGHT) + lab(1040, 580, '4 h', color=LIGHT) + lab(1100, 300, 'us −0.42', size=34, color=R, bold=True) + lab(1100, 510, 'seament −0.93', size=34, color=MID, bold=True) + lab(1100, 460, 'others ≈ −0.9 from 15 min', size=28, color=LIGHT)
S('gapC', 'Gap · C  direct labels', f'<h2>The gap opens in the first 15 minutes</h2>\n<div style="position:relative; width:1664px; height:640px;">{svg}{L}</div>', 'Line chart with labels at the line ends instead of a legend.')

# ---------- Solver A: log bar chart
rowsS = [('chain of 128 coupled cavities · CPU', 440), ('random 3×3 grid, one design · A100', 20), ('random 3×3 grid, batch 8 · A100', 17), ('aLIGO · laptop CPU', 15), ('aLIGO, one design · A100', 1.1)]
bars = ''
for i,(n,s) in enumerate(rowsS):
    w = max(8, math.log10(s) / 3 * 900)
    bars += f'<div style="display:flex; align-items:center; gap:28px;"><p style="width:560px; font-size:30px; color:{INK};">{n}</p><div class="pop" style="--i:{i}; width:{w:.0f}px; height:44px; background:{R if i == 0 else LIGHT};"></div><p style="font-size:32px; font-weight:600; color:{R if i == 0 else INK}; white-space:nowrap;">{s:g}×</p></div>'
S('solverA', 'Solver · A  log bars', f'<h2>The speed-up grows with system size</h2>\n<div style="display:flex; flex-direction:column; gap:26px;">{bars}<p class="cap">Speed-up of value and gradient over the reference, log scale. Batch 32 on the grid: the reference runs out of memory.</p></div>', 'Sorted speed-ups on a log axis.')

# ---------- Solver B: before / after
pairs = [('202 ms', '10 ms', 'value and gradient, random 3×3 grid, A100'), ('out of memory', '190 / s', 'batch 32 on a 64 GB A100'), ('3.4 GB', '0.09 GB', 'scratch memory per design')]
cells = ''.join(f'<div style="display:flex; align-items:baseline; gap:40px; padding:24px 0; border-top:2px solid {RULE};"><p style="width:380px; font-size:56px; color:{LIGHT}; text-decoration:line-through;">{a}</p><p style="width:360px; font-size:72px; font-weight:600; color:{R};">{b}</p><p style="font-size:30px;">{t}</p></div>' for a,b,t in pairs)
S('solverB', 'Solver · B  before / after', f'<h2>Same physics, at the limits of the hardware</h2>\n<div style="display:flex; flex-direction:column;">{cells}</div>', 'Three before-and-after pairs.')

# ---------- Solver C: profile bars
S('solverC', 'Solver · C  where time goes', f'<h2>The reference computes 25× more than it needs</h2>\n<div style="display:flex; flex-direction:column; gap:40px;"><div style="display:flex; align-items:center; gap:32px;"><p style="width:260px; font-size:34px; color:{INK};">evaluated</p><div class="pop" style="--i:0; width:1250px; height:80px; background:{PALE};"></div></div><div style="display:flex; align-items:center; gap:32px;"><p style="width:260px; font-size:34px; color:{INK};">needed</p><div class="pop" style="--i:1; width:50px; height:80px; background:{R};"></div><p style="font-size:34px; color:{R};"><b>4 %</b></p></div><p>632,700 component evaluations per call where 24,823 are needed, memory-bound at 0.12 FLOP per byte. Removing that waste gives 13–20× the throughput.</p></div>', 'One bar comparison carries the computer-science argument.')


# ---------- Timeline C: search methods tried during the competition, one dot per experiment
def day(s):
    m, d = int(s[:2]), int(s[3:])
    return {8: d - 1, 9: 30 + d, 10: 60 + d}[m]
lanes = ['Adam with resets and archives', 'branching and mixed populations', 'learned priors and surrogates', 'public parallel-Adam recipe', 'CMA-ES and differential evolution', 'quasi-Newton and curvature', 'basin hopping and block moves', 'start screening and admission', 'own design library transplants', 'commit and decaying copy']
E = {0: ['08-10','08-11','08-12','08-13','08-14','08-15','08-16','08-17','08-18','08-19','08-20','08-21','08-22','08-31','09-01','09-01','09-01','09-03','09-04','09-04','09-05'],
     1: ['09-05','09-05','09-05','09-06','09-06','09-06','09-06','09-08','09-09','09-09','09-10','09-10','09-10','09-11','09-11','09-20','09-21','09-22'],
     2: ['08-21','08-22','08-23','08-24','08-25','08-26','08-27','08-28','08-29','08-30','08-30','08-31','09-08','09-08','09-21'],
     3: ['09-06','09-07','09-07','09-07','09-08','09-08','09-09','09-09','09-09','09-11','09-11','09-11','09-12','09-13','09-15','09-17','09-19','09-23','09-24','09-25','09-25','09-26','09-27','09-27','09-28','09-28','09-29','09-30','09-30','10-01','10-02','10-03','10-06'],
     4: ['09-21','09-21','09-21','09-21','09-22','09-22','10-05','10-05','10-06','10-06'],
     5: ['09-22','09-22','09-22','10-06','10-07'],
     6: ['09-22','09-22','10-03','10-04','10-04','10-05','10-05','10-07','10-15'],
     7: ['10-07','10-07','10-08','10-08'],
     8: ['10-08','10-09','10-09','10-10','10-10','10-10','10-10','10-10','10-10','10-10','10-11','10-13','10-14','10-14'],
     9: ['10-15','10-15','10-15','10-16','10-16']}
LX0, LX1, DMAX = 560, 1640, 77
def tx(dd): return LX0 + (LX1 - LX0) * dd / DMAX
def ly(i): return 30 + i * 56
el = [f'<rect x="{tx(36):.0f}" y="6" width="{tx(66)-tx(36):.0f}" height="550" fill="{RULE}" opacity="0.5"/>', f'<rect x="{tx(66):.0f}" y="6" width="{tx(76)-tx(66):.0f}" height="550" fill="{R}" opacity="0.06"/>']
for i in range(len(lanes)):
    el.append(f'<line x1="{LX0}" y1="{ly(i)}" x2="{LX1}" y2="{ly(i)}" stroke="{RULE}" stroke-width="1"/>')
main = [(0, 0), (36, 0), (36, 3), (66, 3), (66, 7), (68, 7), (68, 8), (75, 8), (75, 9), (76, 9)]
d = f'M{tx(0):.0f},{ly(0)}'; cl = 0
for dd, ln in main[1:]:
    if ln == cl: d += f' L{tx(dd):.0f},{ly(ln)}'
    else: d += f' L{tx(dd)-16:.0f},{ly(cl)} C{tx(dd):.0f},{ly(cl)} {tx(dd):.0f},{ly(ln)} {tx(dd)+16:.0f},{ly(ln)}'
    cl = ln
el.append(f'<path d="{d}" fill="none" stroke="{R}" stroke-width="5" opacity="0.85" stroke-linejoin="round"/>')
jit = {}
for i, ds in E.items():
    for s in ds:
        dd = day(s); k = (i, dd); n = jit.get(k, 0); jit[k] = n + 1
        x = tx(dd) + (n % 3 - 1) * 8; y = ly(i) + (n // 3) * 8 * (1 if n % 2 else -1)
        el.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="{MID if i == 3 else LIGHT}" opacity="0.9"/>')
el.append(f'<circle cx="{tx(76):.0f}" cy="{ly(9)}" r="14" fill="{R}"/>')
for dd in (25, 42, 59, 75):
    el.append(f'<line x1="{tx(dd):.0f}" y1="560" x2="{tx(dd):.0f}" y2="576" stroke="{LIGHT}" stroke-width="3"/>')
total = sum(len(v) for v in E.values())
svg = f'<svg aria-label="Search methods we tried from August to the 15 October deadline, one lane per method family and one dot per dated experiment. Until early September the dots sit on Adam with resets, branching and learned priors. From 6 September to 6 October most dots sit on the public parallel-Adam recipe, with short side trips to CMA-ES, quasi-Newton and basin moves, all run as variants of that one incumbent. After the 6 October review the dots move within ten days to start screening, our own design library and the commit step of the final submission." width="1664" height="590" viewBox="0 0 1664 590" style="position:absolute; left:0; top:0;">{"".join(el)}</svg>'
L = ''.join(lab(0, ly(i) - 15, n, w=LX0 - 24, align='right', size=24, color=(INK if i in (0, 3, 7, 8, 9) else MID)) for i, n in enumerate(lanes))
L += lab(int(tx(0)), 590, 'Aug', color=LIGHT) + lab(int(tx(31)), 590, 'Sep', color=LIGHT) + lab(int(tx(61)), 590, 'Oct', color=LIGHT)
L += lab(int(tx(38)), ly(0) - 15, 'all variants of one incumbent', size=24, color=MID) + lab(int(tx(66)) - 70, -30, '6 Oct review', size=24, color=R, bold=True) + lab(int(tx(76)) + 18, ly(9) - 15, 'final', size=24, color=R, bold=True)
S('timeC', 'Strategies · C  search methods', f'<h2>How our search strategy evolved</h2>\n<div style="position:relative; width:1664px; height:630px; flex-shrink:0;">{svg}{L}</div>\n<p class="cap">August to the 15 October deadline. Each dot is one dated experiment ({total}). Ticks: submission deadlines. Red: our main line and its changes of course.</p>', 'One lane per family of search methods, time from August to the deadline, one dot per dated experiment. Until early September we worked on Adam with resets and archives, branching populations and learned priors. On 6 September we adopted the public parallel-Adam recipe, and for four weeks almost everything was a variant of it: even the CMA-ES, quasi-Newton and basin-hopping side trips were tested against that one incumbent. After the 6 October review the main line moved within ten days to start screening, then to transplanting our own designs from a library, and finally to the commit step and the decaying copy that went into the final submission. August dates come from the order of our experiment catalog and are approximate.')

order = ['titleA','titleB','titleC','funnelA','funnelB','funnelC','timeC','timeA','timeB','gapA','gapB','gapC','solverA','solverB','solverC']
for k in order: (V/'slides'/f'{k}.html').write_text(slides[k], encoding='utf-8')
deck = {"v":5,"createdOnFiles":{"v":1,"at":"2026-11-26T20:00:00Z"},"lists":"css","format":{"v":1,"shared":["project/deck.css"]},"title":"Talk variants","order":order,
 "sections":{"a":{"description":"Title slide","start":"titleA"},"b":{"description":"Method funnel","start":"funnelA"},"c":{"description":"Strategy timeline","start":"timeC"},"d":{"description":"Where the gap opens","start":"gapA"},"e":{"description":"Simulator","start":"solverA"}},
 "faces":{"inter":{"family":"Inter","href":"https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap"}},"designSystems":[]}
(V/'deck.json').write_text(json.dumps(deck, ensure_ascii=False))
print(len(order))
