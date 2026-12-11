"""Blueprints for the Futures pages: how each megaproject's systems work, drawn as engineering sheets (inline SVG).
Every figure on them is either a physical constant, a published value, or computed here from those (the arithmetic is
in the code, next to the drawing). Each function returns (svg, callouts): numbered callouts match the list under the sheet.
"""
import math

W, H = 1400, 860
INK, DIM, FAINT, RED = '#d6e4ff', 'rgba(200,220,255,.62)', 'rgba(200,220,255,.28)', '#FF2A2A'


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


class Sheet:
    def __init__(self, code, title, scale='NOT TO SCALE', drawn='TIA · FUTURES'):
        self.code, self.title, self.scale, self.o, self.calls, self.drawn = code, title, scale, [], [], drawn

    # ---- primitives
    def add(self, s): self.o.append(s)
    def line(self, x1, y1, x2, y2, c=INK, w=1.2, dash=None, arrow=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        a = f' marker-end="url(#{arrow})"' if arrow else ''
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d}{a}/>')
    def path(self, d, c=INK, w=1.2, fill='none', dash=None, arrow=None, op=1):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        a = f' marker-end="url(#{arrow})"' if arrow else ''
        self.add(f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{fill}"{da}{a} opacity="{op}"/>')
    def circle(self, cx, cy, r, c=INK, w=1.2, fill='none', dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" stroke="{c}" stroke-width="{w}" fill="{fill}"{da}/>')
    def ellipse(self, cx, cy, rx, ry, c=INK, w=1.2, dash=None, rot=0):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" stroke="{c}" stroke-width="{w}" fill="none"{da} transform="rotate({rot} {cx:.1f} {cy:.1f})"/>')
    def rect(self, x, y, w_, h_, c=INK, w=1.2, fill='none', dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w_:.1f}" height="{h_:.1f}" stroke="{c}" stroke-width="{w}" fill="{fill}"{da}/>')
    def text(self, x, y, s, size=12, c=INK, anchor='start', w=400, ls=0.04, up=False):
        t = esc(s).upper() if up else esc(s)
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{c}" text-anchor="{anchor}" font-weight="{w}" letter-spacing="{ls}em">{t}</text>')
    def lines(self, x, y, rows, size=12, c=DIM, lh=1.45, anchor='start'):
        for i, r in enumerate(rows):
            self.text(x, y + i * size * lh, r, size, c, anchor)

    # ---- drafting conventions
    def panel(self, x, y, w_, h_, letter, name):
        self.rect(x, y, w_, h_, FAINT, 1)
        self.rect(x, y, 34, 26, INK, 1)
        self.text(x + 17, y + 18, letter, 13, INK, 'middle', 600)
        self.text(x + 46, y + 18, name, 12, INK, ls=0.14, up=True)
    def call(self, x, y, tx, ty, text, red=False):
        """A numbered callout: a leader from the point (x, y) to a ring at (tx, ty)."""
        n = len(self.calls) + 1; c = RED if red else INK
        self.circle(x, y, 2.4, c, 1, c)
        dx, dy = tx - x, ty - y; L = math.hypot(dx, dy) or 1
        self.line(x, y, tx - dx / L * 11, ty - dy / L * 11, c, 0.9)
        self.circle(tx, ty, 11, c, 1.1, '#04070d')
        self.text(tx, ty + 4.2, str(n), 11, c, 'middle', 600)
        self.calls.append(text)
    def dim(self, x1, y1, x2, y2, label, off=0, c=DIM):
        """A dimension line with end ticks and its label in the middle."""
        ang = math.atan2(y2 - y1, x2 - x1); nx, ny = -math.sin(ang) * off, math.cos(ang) * off
        a, b = (x1 + nx, y1 + ny), (x2 + nx, y2 + ny)
        self.line(*a, *b, c, 0.9)
        for p in (a, b):
            self.line(p[0] - math.cos(ang + 0.785) * 6, p[1] - math.sin(ang + 0.785) * 6, p[0] + math.cos(ang + 0.785) * 6, p[1] + math.sin(ang + 0.785) * 6, c, 0.9)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; deg = math.degrees(ang)
        if deg > 90 or deg < -90: deg += 180
        self.add(f'<text x="{mx:.1f}" y="{my - 6:.1f}" font-size="11" fill="{c}" text-anchor="middle" transform="rotate({deg:.1f} {mx:.1f} {my:.1f})">{esc(label)}</text>')
    def box(self, x, y, w_, h_, head, rows=(), red=False):
        c = RED if red else INK
        self.rect(x, y, w_, h_, c, 1.1, 'rgba(4,7,13,.9)')
        self.line(x, y + 24, x + w_, y + 24, c, 0.8)
        self.text(x + 10, y + 16, head, 11, c, ls=0.12, up=True, w=600)
        self.lines(x + 10, y + 42, rows, 11, DIM, 1.45)
    def arrow(self, x1, y1, x2, y2, red=False, w=1.4):
        self.line(x1, y1, x2, y2, RED if red else INK, w, arrow='ar' if red else 'ai')

    def svg(self):
        grid = ('<pattern id="g1" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="rgba(120,170,255,.07)" stroke-width="1"/></pattern>'
                '<pattern id="g2" width="100" height="100" patternUnits="userSpaceOnUse"><rect width="100" height="100" fill="url(#g1)"/><path d="M100 0H0V100" fill="none" stroke="rgba(120,170,255,.14)" stroke-width="1"/></pattern>')
        mk = ''.join(f'<marker id="{i}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>'
                     for i, c in (('ai', INK), ('ar', RED), ('ad', DIM)))
        tb = self._titleblock()
        return (f'<svg class="bp-svg" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{esc(self.title)}: blueprint" '
                f'font-family="JetBrains Mono, ui-monospace, monospace"><defs>{grid}{mk}</defs>'
                f'<rect width="{W}" height="{H}" fill="#04070d"/><rect width="{W}" height="{H}" fill="url(#g2)"/>'
                f'<rect x="12" y="12" width="{W - 24}" height="{H - 24}" fill="none" stroke="{INK}" stroke-width="2"/>'
                + ''.join(self.o) + tb + '</svg>')

    def _titleblock(self):
        x, y, w_, h_ = W - 432, H - 92, 420, 80
        s = [f'<rect x="{x}" y="{y}" width="{w_}" height="{h_}" fill="#04070d" stroke="{INK}" stroke-width="1.4"/>',
             f'<line x1="{x}" y1="{y + 28}" x2="{x + w_}" y2="{y + 28}" stroke="{INK}" stroke-width="0.8"/>',
             f'<line x1="{x + 140}" y1="{y + 28}" x2="{x + 140}" y2="{y + h_}" stroke="{INK}" stroke-width="0.8"/>',
             f'<line x1="{x + 290}" y1="{y + 28}" x2="{x + 290}" y2="{y + h_}" stroke="{INK}" stroke-width="0.8"/>',
             f'<text x="{x + 12}" y="{y + 19}" font-size="13" fill="{INK}" letter-spacing=".12em" font-weight="600">{esc(self.title.upper())}</text>',
             f'<text x="{x + 12}" y="{y + 46}" font-size="9" fill="{DIM}" letter-spacing=".14em">SHEET</text><text x="{x + 12}" y="{y + 66}" font-size="14" fill="{RED}">{self.code}</text>',
             f'<text x="{x + 152}" y="{y + 46}" font-size="9" fill="{DIM}" letter-spacing=".14em">SCALE</text><text x="{x + 152}" y="{y + 66}" font-size="11" fill="{INK}">{esc(self.scale)}</text>',
             f'<text x="{x + 302}" y="{y + 46}" font-size="9" fill="{DIM}" letter-spacing=".14em">DRAWN</text><text x="{x + 302}" y="{y + 66}" font-size="11" fill="{INK}">{esc(self.drawn)}</text>']
        return ''.join(s)


# ======================================================================= BP-01  the Dyson swarm
def dyson():
    S = Sheet('BP-01', 'Dyson swarm')
    # --- A: the loop on Mercury
    S.panel(30, 30, 820, 500, 'A', 'The build loop: Mercury taken apart to make collectors')
    sx, sy = 120, 290
    for r in range(30, 64, 6): S.circle(sx, sy, r, RED if r == 30 else 'rgba(255,42,42,.35)', 1)
    S.text(sx, sy + 92, 'SUN', 11, DIM, 'middle', ls=.2)
    for k in range(9):   # rays
        a = -0.7 + k * 0.17; S.line(sx + 70 * math.cos(a), sy + 70 * math.sin(a), sx + 200 * math.cos(a), sy + 200 * math.sin(a), 'rgba(255,42,42,.25)', 1, '3 5')
    mx, my, mr = 520, 300, 120    # Mercury
    S.circle(mx, my, mr, INK, 1.6)
    S.path(f'M{mx - mr} {my} A{mr} {mr * .32} 0 0 0 {mx + mr} {my}', DIM, 1, dash='4 4')   # equator
    S.dim(mx - mr, my + mr + 26, mx + mr, my + mr + 26, 'DIAMETER 4,879 km')
    # mines, refinery, driver
    S.rect(mx - 70, my - 78, 44, 22, INK); S.rect(mx - 20, my - 92, 60, 30, INK)
    S.path(f'M{mx - 26} {my - 67} L{mx - 20} {my - 77}', INK)
    S.call(mx - 48, my - 67, mx - 150, my - 160, 'Strip mines on Mercury’s surface. The rock is rich in silicon and magnesium, with aluminium, calcium and sulfur: the stuff of mirror and solar film. An iron core most of its width lies deeper.')
    S.call(mx + 10, my - 77, mx + 40, my - 175, 'Refinery: ore is reduced to metal and drawn into film a few micrometres thick, using power from collectors already in orbit.')
    # mass driver along the equator to the right
    S.path(f'M{mx - 30} {my + 18} Q{mx + 60} {my + 40} {mx + mr + 6} {my + 20}', RED, 2.4)
    for k in range(10):
        t = k / 9; x = (1 - t) ** 2 * (mx - 30) + 2 * (1 - t) * t * (mx + 60) + t * t * (mx + mr + 6); y = (1 - t) ** 2 * (my + 18) + 2 * (1 - t) * t * (my + 40) + t * t * (my + 20)
        S.line(x, y - 5, x, y + 5, RED, 1)
    S.call(mx + 60, my + 34, mx + 40, my + 150, 'Mass driver: a magnetic launch track. Packages leave at over 4.25 km/s, Mercury’s escape velocity. With no air, nothing slows them.', True)
    # launched packages becoming collectors in solar orbit
    S.path(f'M{mx + mr + 6} {my + 20} C{mx + 230} {my + 10} {mx + 260} {my - 120} {mx + 220} {my - 200}', RED, 1.4, dash='6 5', arrow='ar')
    for k, (px, py) in enumerate([(mx + 200, my - 208), (mx + 236, my - 168), (mx + 170, my - 230)]):
        S.path(f'M{px - 16} {py - 3} L{px + 16} {py + 3}', INK, 3)
    S.call(mx + 236, my - 168, mx + 290, my - 120, 'Collectors unfold in solar orbit, each on its own circular path: a swarm, not a solid shell.')
    # power beamed back
    S.path(f'M{mx + 168} {my - 222} Q{mx + 30} {my - 210} {mx - 2} {my - 102}', RED, 1.2, dash='2 4', arrow='ar')
    S.call(mx + 70, my - 202, mx - 20, my - 236, 'Power beamed back by microwave or laser to receivers on Mercury: more collectors mean more power, which means more mining. The loop feeds itself.', True)
    S.lines(56, 470, ['Flux at Mercury (0.387 AU): 1,361 ÷ 0.387² ≈ 9,100 W/m², 6.7× Earth’s.',
                      'Mercury: mass 3.30 × 10²³ kg · escape velocity 4.25 km/s · no atmosphere.'], 11)
    # --- B: one collector, side section
    S.panel(870, 30, 500, 500, 'B', 'One collector, in section')
    cx, cy = 1120, 250
    S.path(f'M{cx - 170} {cy + 40} L{cx + 170} {cy - 40}', INK, 2.2)     # the film, tilted to the sun
    S.path(f'M{cx - 170} {cy + 47} L{cx + 170} {cy - 33}', DIM, 1)
    for k in range(6):
        y0 = 120 + k * 16; S.line(900, y0, cx - 120 + k * 50, cy + 28 - k * 12, 'rgba(255,42,42,.5)', 1, arrow='ar')
    S.text(900, 110, 'SUNLIGHT', 10, RED, ls=.2)
    S.rect(cx - 18, cy - 4, 36, 26, INK, 1.2, '#04070d')
    S.path(f'M{cx} {cy + 22} L{cx - 10} {cy + 60} L{cx + 10} {cy + 60} Z', INK)
    for k in range(4): S.path(f'M{cx - 30 + k * 4} {cy + 80 + k * 14} q30 -10 60 0', RED, 1)
    S.call(cx - 120, cy + 32, cx - 150, cy + 120, 'Thin film, about 1 kg per square metre with its frame: photovoltaic or mirror. At that density, enough film to ring the Sun at Earth’s distance weighs about as much as Mercury.')
    S.call(cx + 120, cy - 30, cx + 160, cy - 110, 'Attitude by light pressure alone: reflective tabs on the rim are switched to steer, as on a solar sail. No fuel.')
    S.call(cx, cy + 8, cx + 130, cy + 40, 'Power unit and phased-array transmitter, beaming to receivers on Mercury, on Earth, or to craft.', True)
    S.dim(cx - 170, cy + 140, cx + 170, cy + 140, 'ONE UNIT: 1 km² ≈ 1,000 t')
    S.lines(892, 440, ['At 1 AU each km² catches 1.36 GW of sunlight;', 'at Mercury’s distance, 9.1 GW.',
                       'Why not a shell: a rigid sphere round a star is', 'unstable (no force holds it centred) and no', 'material is strong enough. Separate orbits are.'], 11)
    # --- C: the growth
    S.panel(30, 550, 900, 280, 'C', 'Growth: why it could take decades, not millennia')
    gx, gy, gw, gh = 90, 590, 760, 200
    S.line(gx, gy + gh, gx + gw, gy + gh, INK, 1); S.line(gx, gy, gx, gy + gh, INK, 1)
    # power captured if the swarm doubles every year from one square kilometre at Mercury's distance (9.1 GW at 30 % = 2.7 GW)
    P0, L = 2.7e9, 3.828e26
    pts = []
    for yr in range(0, 81):
        P = min(P0 * 2 ** yr * 0.3 / 0.3, L * 0.3)
        lx = gx + yr / 80 * gw; ly = gy + gh - (math.log10(P) - 9) / (27 - 9) * gh; pts.append((lx, ly))
    S.path('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts), RED, 2)
    for e in (12, 15, 18, 21, 24, 27):
        y = gy + gh - (e - 9) / 18 * gh; S.line(gx - 5, y, gx + gw, y, FAINT, 0.6, '2 6'); S.text(gx - 10, y + 4, f'10^{e} W', 10, DIM, 'end')
    for yr in range(0, 81, 10): S.text(gx + yr / 80 * gw, gy + gh + 16, f'{yr} yr', 10, DIM, 'middle')
    yh = gy + gh - (math.log10(19.7e12) - 9) / 18 * gh; S.line(gx, yh, gx + gw, yh, INK, 0.8, '6 4'); S.text(gx + gw - 4, yh - 6, 'ALL HUMAN ENERGY USE TODAY ≈ 20 TW', 10, INK, 'end')
    S.text(gx + 10, gy + 14, 'Power caught, if the swarm doubles once a year from a single km² at Mercury', 11, DIM)
    S.lines(950, 600, ['The loop is exponential: each collector pays', 'for the next. One km² doubling yearly',
                       'passes humanity’s whole energy use in about', '13 years, and the Sun’s output (3.83 × 10²⁶ W)',
                       'in under 60. The limits in practice are mining,', 'refining and heat, not the size of the Sun.'], 12, INK)
    return S.svg(), S.calls


# ======================================================================= BP-02  asteroid mining
def belt():
    S = Sheet('BP-02', 'Asteroid mining')
    S.panel(30, 30, 640, 520, 'A', 'The route: belt to Earth on a Hohmann transfer')
    cx, cy, k = 330, 300, 78     # 1 AU = 78 px
    S.circle(cx, cy, 10, RED, 1.4, 'rgba(255,42,42,.25)'); S.text(cx, cy + 28, 'SUN', 10, DIM, 'middle', ls=.2)
    S.circle(cx, cy, k * 1.0, INK, 1); S.text(cx + k + 6, cy - 6, 'EARTH 1.00 AU', 10, INK)
    S.circle(cx, cy, k * 1.524, DIM, 0.8, dash='3 4'); S.text(cx - k * 1.524 - 6, cy - 6, 'MARS 1.52', 10, DIM, 'end')
    S.circle(cx, cy, k * 2.1, FAINT, 0.6); S.circle(cx, cy, k * 3.3, FAINT, 0.6)
    import random; rnd = random.Random(7)
    for _ in range(420):
        r = k * (2.1 + rnd.random() * 1.2); a = rnd.random() * 6.283
        if abs(r / k - 2.5) < .03 or abs(r / k - 2.82) < .02: continue
        S.add(f'<circle cx="{cx + r * math.cos(a):.1f}" cy="{cy + r * math.sin(a):.1f}" r=".9" fill="{DIM}"/>')
    a_t = (2.7 + 1.0) / 2; e = (2.7 - 1.0) / (2.7 + 1.0); b_t = a_t * math.sqrt(1 - e * e)
    # the transfer ellipse, sun at a focus: perihelion at Earth (left), aphelion at 2.7 AU (right)
    fx = cx - (a_t - 1.0) * k + a_t * k     # centre of ellipse
    S.path(f'M{cx + 2.7 * k:.1f} {cy} A{a_t * k:.1f} {b_t * k:.1f} 0 0 1 {cx - 1.0 * k:.1f} {cy}', RED, 2, arrow='ar')
    S.path(f'M{cx - 1.0 * k:.1f} {cy} A{a_t * k:.1f} {b_t * k:.1f} 0 0 1 {cx + 2.7 * k:.1f} {cy}', 'rgba(255,42,42,.3)', 1, dash='3 5')
    S.call(cx + 2.7 * k, cy, cx + 2.7 * k - 30, cy - 120, 'Departure from a belt asteroid at 2.7 AU. Burn Δv₁ = 4.8 km/s retrograde to drop into the transfer orbit.', True)
    S.call(cx - 1.0 * k, cy, cx - 1.0 * k - 40, cy + 110, 'Arrival at 1 AU after 1.26 years (half the transfer orbit’s period). Matching Earth would take Δv₂ = 6.2 km/s, but aerobraking in Earth’s upper atmosphere can do most of it.', True)
    S.dim(cx - 1.0 * k, cy + 190, cx + 2.7 * k, cy + 190, 'TRANSFER ORBIT: a = 1.85 AU, e = 0.46')
    S.lines(56, 520, ['Freight leaves once per synodic period, every 1.29 years, so a fleet runs in staggered waves.'], 11)
    # --- B: the refinery
    S.panel(690, 30, 680, 520, 'B', 'The station on a metal asteroid: the carbonyl refinery')
    ax, ay = 860, 380
    S.path(f'M{ax - 140} {ay + 60} Q{ax - 150} {ay - 40} {ax - 60} {ay - 70} Q{ax + 40} {ay - 100} {ax + 120} {ay - 40} Q{ax + 170} {ay + 30} {ax + 90} {ay + 80} Q{ax - 40} {ay + 110} {ax - 140} {ay + 60}', INK, 1.6)
    S.text(ax - 10, ay + 30, 'M-TYPE ASTEROID: IRON–NICKEL', 10, DIM, 'middle', ls=.1)
    # solar concentrator
    S.path(f'M{ax - 150} {ay - 250} Q{ax - 70} {ay - 190} {ax - 150} {ay - 130}', INK, 2)
    for k2 in range(5): S.line(ax - 330, ay - 240 + k2 * 25, ax - 150 + (abs(k2 - 2) * 4), ay - 240 + k2 * 25, 'rgba(255,42,42,.45)', 1)
    S.path(f'M{ax - 106} {ay - 190} L{ax - 50} {ay - 74}', RED, 1.4, dash='3 3')
    S.call(ax - 120, ay - 200, ax - 200, ay - 120, 'Solar concentrator: sunlight focused to heat and crack the surface (optical mining) and to run the furnace. No fuel is burned.')
    S.call(ax - 50, ay - 74, ax + 30, ay - 170, 'Excavator and magnetic separator: the metal grains, iron and nickel, are pulled out of the crushed rock.')
    # carbonyl loop boxes
    S.box(1030, 110, 300, 92, 'Carbonyl reactor', ['CO gas over the metal: nickel and', 'iron form gaseous carbonyls,', 'Ni(CO)₄ and Fe(CO)₅.'])
    S.box(1030, 232, 300, 92, 'Distillation', ['Separated by boiling point:', 'Ni(CO)₄ boils at 43 °C,', 'Fe(CO)₅ at 103 °C.'])
    S.box(1030, 354, 300, 92, 'Decomposition', ['Heated, each gives up pure metal,', 'deposited straight onto a form:', 'parts, plate, wire, beams.'], red=True)
    S.arrow(1180, 202, 1180, 232); S.arrow(1180, 324, 1180, 354)
    S.path('M1330 400 Q1362 260 1330 140', RED, 1.4, dash='5 4', arrow='ar'); S.add(f'<text x="1356" y="270" font-size="10" fill="{RED}" text-anchor="middle" letter-spacing=".12em" transform="rotate(-90 1356 270)">CO RECYCLED</text>')
    S.call(1030, 156, 960, 150, 'The Mond process, used on Earth since the 1890s to purify nickel. In space it is easier: no air to leak into, and the carbon monoxide goes round and round.', True)
    S.lines(712, 480, ['C-type (carbon-rich) asteroids give water instead: split by electrolysis into hydrogen', 'and oxygen, it is the freighters’ propellant.'], 11)
    # --- C: chain
    S.panel(30, 570, 1340, 220, 'C', 'From rock to structure')
    steps = [('Prospect', ['Spectra sort the belt:', 'C carbon-rich, S stony,', 'M metal.']), ('Anchor', ['Tethers and nets hold', 'the station on a body', 'with almost no gravity.']),
             ('Excavate', ['Optical mining with', 'concentrated sunlight;', 'regolith is gathered.']), ('Separate', ['Magnets pull out the', 'iron–nickel grains.']),
             ('Refine', ['Carbonyl process:', 'metal of very high', 'purity.']), ('Ship', ['Freighters on transfer', 'orbits, 1.26 years', 'to Earth’s orbit.'])]
    for i, (h, r) in enumerate(steps):
        x = 54 + i * 220; S.box(x, 618, 190, 110, f'{i + 1:02d} {h}', r, red=(i == 4))
        if i < 5: S.arrow(x + 192, 673, x + 218, 673)
    return S.svg(), S.calls


# ======================================================================= BP-03  terraforming Mars
def mars():
    S = Sheet('BP-03', 'Terraforming Mars')
    S.panel(30, 30, 900, 520, 'A', 'Shield, mirrors, factories, impacts')
    sx, sy = 70, 260
    S.text(sx, sy - 160, 'SOLAR WIND →', 11, RED, ls=.14)
    for k in range(9):
        y = 120 + k * 32; S.line(60, y, 210, y, 'rgba(255,42,42,.5)', 1, arrow='ar')
    # the dipole at L1 and its field
    dx, dy = 300, 280
    S.rect(dx - 12, dy - 22, 24, 44, INK, 1.4, '#04070d'); S.text(dx, dy + 4, 'B', 12, INK, 'middle', 600)
    for r in (40, 70, 105):
        S.path(f'M{dx} {dy - 22} C{dx - r} {dy - 22 - r} {dx - r} {dy + 22 + r} {dx} {dy + 22}', DIM, 1)
        S.path(f'M{dx} {dy - 22} C{dx + r} {dy - 22 - r} {dx + r} {dy + 22 + r} {dx} {dy + 22}', DIM, 1)
    # deflected wind and the magnetotail sheltering Mars
    for s in (-1, 1):
        S.path(f'M210 {dy + s * 40} Q{dx - 40} {dy + s * 150} {dx + 120} {dy + s * 170} L870 {dy + s * 190}', 'rgba(255,42,42,.55)', 1.2, arrow='ar')
    S.path(f'M{dx + 60} {dy - 120} Q{dx + 300} {dy - 90} 860 {dy - 110}', FAINT, 1, dash='4 5'); S.path(f'M{dx + 60} {dy + 120} Q{dx + 300} {dy + 90} 860 {dy + 110}', FAINT, 1, dash='4 5')
    S.call(dx, dy - 22, dx - 30, dy - 150, 'Magnetic dipole at Mars’ L1 point, about 1.08 million km (320 Mars radii) sunward. Proposed by NASA in 2017: it puts Mars inside its magnetotail, out of the solar wind that has been stripping its air.', True)
    mx, my, mr = 690, 280, 92
    S.circle(mx, my, mr, INK, 1.6); S.text(mx, my + mr + 22, 'MARS · 6,779 km', 10, DIM, 'middle', ls=.12)
    S.path(f'M{mx - 40} {my + mr - 10} A{mr} {mr} 0 0 0 {mx + 40} {my + mr - 10}', INK, 3)     # south cap
    # orbital mirror focusing on the south pole
    S.path(f'M{mx + 150} {my + 170} Q{mx + 190} {my + 140} {mx + 170} {my + 100}', INK, 2.2)
    S.line(mx + 172, my + 138, mx + 20, my + mr - 4, RED, 1.2, '3 3')
    S.call(mx + 172, my + 138, mx + 200, my + 200, 'Mirror in orbit (a statite held by light pressure) aimed at the south polar cap, to warm it and release its frozen carbon dioxide.')
    S.call(mx, my + mr - 6, mx - 90, my + 180, 'South polar cap: water ice under a layer of CO₂ ice. All the accessible CO₂ on Mars has been estimated at only about 2 kPa of pressure: not enough on its own.')
    S.rect(mx - 30, my - 30, 20, 14, INK); S.line(mx - 22, my - 30, mx - 22, my - 50, INK, 1); S.path(f'M{mx - 22} {my - 50} q6 -8 0 -16 q-6 -8 0 -16', DIM, 1)
    S.call(mx - 20, my - 30, mx - 120, my - 140, 'Factories making super-greenhouse gases (fluorine compounds such as perfluoropropane), thousands of times more warming per kilogram than CO₂, from elements in Martian rock.')
    S.path(f'M{mx + 200} {my - 210} Q{mx + 140} {my - 170} {mx + 60} {my - 80}', INK, 1.2, dash='6 4', arrow='ai'); S.circle(mx + 204, my - 214, 7, INK, 1.2)
    S.call(mx + 160, my - 182, mx + 90, my - 225, 'Icy bodies steered in from the outer system: water, nitrogen and ammonia, the volatiles Mars lacks, delivered by controlled impact.')
    # --- B: the pressure ladder
    S.panel(950, 30, 420, 520, 'B', 'Air pressure: what each level means')
    lx, ly0, ly1 = 1010, 90, 500
    S.line(lx, ly0, lx, ly1, INK, 1.4)
    def y(p): return ly1 - (math.log10(p) - math.log10(0.1)) / (math.log10(200) - math.log10(0.1)) * (ly1 - ly0)
    for p in (0.1, 1, 10, 100):
        S.line(lx - 6, y(p), lx, y(p), INK, 1); S.text(lx - 10, y(p) + 4, f'{p:g} kPa', 10, DIM, 'end')
    marks = [(0.6, 'Mars today, 0.6 kPa', RED), (0.611, None, None), (6.3, 'Armstrong limit, 6.3 kPa (blood boils below)', INK),
             (16, 'Oxygen as at 2,000 m up, ~16 kPa: easy breathing', INK), (21.2, 'Oxygen at Earth’s sea level, 21 kPa', DIM), (101.3, 'Earth at sea level, 101.3 kPa', INK)]
    for p, label, c in marks:
        if not label: continue
        S.line(lx, y(p), lx + 22, y(p), c, 1.4); S.circle(lx, y(p), 3, c, 1, c); S.text(lx + 28, y(p) + 4, label, 10.5, c)
    S.text(lx + 28, y(0.611) - 12, 'Triple point, 0.61 kPa: no liquid water below', 10.5, DIM)
    S.lines(972, 516, ['Above 6.3 kPa people need only an oxygen', 'mask, not a pressure suit.'], 10)
    # --- C: the stages
    S.panel(30, 570, 1340, 220, 'C', 'The stages, in order (the times are a possible schedule, not a forecast)')
    st = [('Shield', ['The L1 dipole stops', 'the loss of air.']), ('Warm', ['Mirrors and greenhouse', 'gases: the poles give', 'up CO₂ and water.']),
          ('Thicken', ['Imported volatiles: past', '6.3 kPa, suits give', 'way to masks.']), ('Water', ['Liquid seas in the', 'northern lowlands.']),
          ('Life', ['Microbes, lichens,', 'mosses, then plants:', 'oxygen, slowly.']), ('Towns', ['Pressurised towns', 'from the first stage;', 'open air at the last.'])]
    for i, (h, r) in enumerate(st):
        x = 54 + i * 220; S.box(x, 618, 190, 110, f'{i + 1:02d} {h}', r, red=(i == 0))
        if i < 5: S.arrow(x + 192, 673, x + 218, 673)
    return S.svg(), S.calls


# ======================================================================= BP-04  repairing the Earth
def earth():
    S = Sheet('BP-04', 'Repairing the Earth')
    S.panel(30, 30, 820, 520, 'A', 'Direct air capture, and storage as stone')
    # contactor
    S.rect(70, 120, 200, 150, INK, 1.4)
    for k in range(4): S.circle(110 + k * 40, 150, 14, INK, 1); S.line(96 + k * 40, 150, 124 + k * 40, 150, INK, .8)
    for k in range(7): S.line(80 + k * 27, 180, 80 + k * 27, 260, DIM, 1)
    for k in range(4): S.arrow(20 + 0, 200 + k * 16, 66, 200 + k * 16)
    S.text(40, 186, 'AIR, ~0.04% CO₂', 9.5, DIM)
    S.call(110, 150, 120, 85, 'Fans draw air through the contactor. At today’s 427 ppm a tonne of CO₂ is spread through about 1,500 tonnes of air, and no filter takes all of it.')
    S.call(160, 220, 330, 100, 'Solid sorbent (amine-coated filters) binds the CO₂ as the air passes.')
    S.arrow(270, 195, 340, 195, True)
    S.rect(340, 150, 150, 100, RED, 1.4); S.text(415, 175, 'REGENERATION', 10, RED, 'middle', ls=.12)
    S.lines(415, 198, ['Heated to', '~100 °C: pure', 'CO₂ released'], 10, DIM, 1.35, 'middle')
    S.call(490, 160, 560, 110, 'Low-grade heat, around 100 °C, frees the CO₂ and readies the sorbent to capture again. The heat can be waste heat or geothermal.', True)
    S.arrow(490, 200, 560, 200, True)
    S.rect(560, 170, 110, 60, INK, 1.2); S.text(615, 196, 'DISSOLVE', 10, INK, 'middle', ls=.12); S.text(615, 214, '≈ 25 t water / t', 9.5, DIM, 'middle')
    # injection into basalt
    gy = 300; S.line(40, gy, 830, gy, INK, 1.4); S.text(50, gy - 8, 'GROUND', 9.5, DIM, ls=.14)
    S.line(615, 230, 615, 470, RED, 2.2, arrow='ar')
    for k in range(9):
        y0 = gy + 20 + k * 20; S.path(f'M60 {y0} q40 -6 80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0', FAINT, .8)
    S.dim(660, gy, 660, 470, '400–800 m')
    for k in range(14):
        S.add(f'<rect x="{560 + (k * 37) % 120:.0f}" y="{430 + (k * 13) % 50:.0f}" width="6" height="6" fill="{RED}" opacity=".7" transform="rotate(45 {563 + (k * 37) % 120:.0f} {433 + (k * 13) % 50:.0f})"/>')
    S.call(620, 450, 760, 380, 'Into basalt: the CO₂-laden water reacts with calcium, magnesium and iron in the rock and becomes carbonate minerals. At the CarbFix site in Iceland over 95% was mineral in under two years.', True)
    S.lines(56, 500, ['1 ppm of CO₂ in the air = 2.13 billion t of carbon = 7.8 billion t of CO₂.',
                      'Back from 427 to 300 ppm: 127 × 7.8 ≈ 990 billion t. At 10 billion t a year, a century.'], 11, INK)
    # --- B: the shade
    S.panel(870, 30, 500, 520, 'B', 'The sunshade at L1 (after Angel, 2006)')
    S.circle(910, 170, 24, RED, 1.4, 'rgba(255,42,42,.2)'); S.text(910, 212, 'SUN', 9.5, DIM, 'middle', ls=.14)
    S.circle(1330, 170, 12, INK, 1.4); S.text(1330, 200, 'EARTH', 9.5, DIM, 'middle', ls=.14)
    S.line(934, 170, 1318, 170, FAINT, 1, '3 5')
    S.ellipse(1230, 170, 16, 46, INK, 1.4); S.text(1230, 236, 'L1', 11, INK, 'middle', 600)
    S.dim(1230, 260, 1330, 260, '1.5 million km')
    for k in range(5): S.line(940, 140 + k * 15, 1215, 150 + k * 10, 'rgba(255,42,42,.4)', 1)
    for k in range(5): S.line(1246, 150 + k * 10, 1320, 112 + k * 30 + (k - 2) * 10, 'rgba(255,42,42,.25)', 1, '2 3')
    S.call(1230, 140, 1150, 100, 'A cloud of about 16 trillion flyers, 100,000 km long, held near L1 in line with the Sun. It turns aside 1.8% of the sunlight bound for Earth.', True)
    # one flyer
    fx, fy = 1080, 390
    S.circle(fx, fy, 70, INK, 1.4)
    for k in range(10):
        for j in range(10):
            px, py = fx - 60 + k * 13, fy - 60 + j * 13
            if (px - fx) ** 2 + (py - fy) ** 2 < 62 ** 2: S.circle(px, py, 2.2, DIM, .6)
    for a in (0, 90, 180, 270):
        r = math.radians(a); S.rect(fx + 74 * math.cos(r) - 7, fy + 74 * math.sin(r) - 4, 14, 8, RED, 1)
    S.dim(fx - 70, fy + 92, fx + 70, fy + 92, '≈ 0.6 m')
    S.call(fx + 40, fy - 30, fx + 140, fy - 70, 'One flyer: transparent film pierced with small holes, about 0.6 m across and a gram in weight. It bends the light aside instead of blocking it, so the light pushes on it less.')
    S.call(fx + 74, fy, fx + 150, fy + 40, 'Steered by light pressure alone: tabs on the rim change how much sunlight they reflect.', True)
    S.lines(892, 500, ['Total about 20 million tonnes. Proposed launch: stacks of 800,000', 'from electromagnetic launchers, over about ten years.'], 10.5)
    # --- C
    S.panel(30, 570, 1340, 220, 'C', 'Doing both: the shade buys time, the capture removes the cause')
    st = [('Shade', ['1.8% less sunlight', 'offsets much of the', 'warming within years.']), ('Capture', ['Air capture, forests,', 'soils, crushed rock', 'spread on fields.']),
          ('Store', ['Mineral storage in', 'basalt: stone, for', 'good.']), ('Fall', ['CO₂ down towards', '300 ppm over about', 'a century.']), ('Lift', ['The shade is thinned', 'and steered away as', 'the carbon comes down.'])]
    for i, (h, r) in enumerate(st):
        x = 54 + i * 265; S.box(x, 618, 230, 110, f'{i + 1:02d} {h}', r, red=(i == 2))
        if i < 4: S.arrow(x + 232, 673, x + 262, 673)
    return S.svg(), S.calls


# ======================================================================= BP-05  Europa
def europa():
    S = Sheet('BP-05', 'A town under Europa')
    S.panel(30, 30, 820, 760, 'A', 'Section: surface to seafloor (depths to scale on the right)')
    x0, x1, top = 70, 640, 110
    km = 4.9   # px per km: 140 km over ~690 px
    ice, ocean = 20, 100
    S.line(x0, top, x1, top, INK, 2)
    S.text(x1, top - 12, 'SURFACE −160 °C · RADIATION ≈ 5.4 Sv A DAY', 10.5, RED, 'end', ls=.08)
    S.rect(x0, top, x1 - x0, ice * km, INK, 1.2, 'rgba(214,228,255,.05)')
    S.line(x0, top + ice * km * 0.35, x1, top + ice * km * 0.35, DIM, .8, '6 4'); S.text(x1 - 6, top + ice * km * 0.35 - 6, 'BRITTLE ICE ABOVE · WARMER, SLOWLY CONVECTING ICE BELOW', 9, DIM, 'end')
    S.rect(x0, top + ice * km, x1 - x0, ocean * km, INK, 1.2, 'rgba(60,120,200,.08)')
    S.rect(x0, top + (ice + ocean) * km, x1 - x0, 690 - (ice + ocean) * km - 0, INK, 1.2, 'rgba(255,120,60,.05)')
    S.text((x0 + x1) / 2, top + (ice + ocean / 2) * km, 'OCEAN', 13, DIM, 'middle', ls=.4)
    S.text((x0 + x1) / 2, top + (ice + ocean) * km + 40, 'ROCKY MANTLE', 11, DIM, 'middle', ls=.3)
    # vents on the seafloor
    for vx in (180, 420, 540):
        S.path(f'M{vx} {top + (ice + ocean) * km} l-8 -18 l16 0 z', INK, 1)
        S.path(f'M{vx} {top + (ice + ocean) * km - 18} q-6 -14 0 -28 q6 -14 0 -28', RED, 1, dash='3 3')
    S.call(420, top + (ice + ocean) * km - 30, 520, top + (ice + ocean) * km - 120, 'Hydrothermal vents on the seafloor are possible: Jupiter’s tides heat the interior. If anywhere in the Solar System holds life of a second origin, it may be here.', True)
    # the shaft and the town
    sx = 300
    S.line(sx - 6, top, sx - 6, top + ice * km * 0.62, INK, 1); S.line(sx + 6, top, sx + 6, top + ice * km * 0.62, INK, 1)
    S.rect(sx - 16, top - 22, 32, 22, INK, 1.2, '#04070d'); S.text(sx, top - 28, 'HEAD', 9, DIM, 'middle', ls=.14)
    ty = top + 14 * km * 0.42
    for i, (dx2, w2) in enumerate([(-120, 90), (-20, 120), (110, 80)]):
        S.rect(sx + dx2, ty + i * 18, w2, 34, RED if i == 1 else INK, 1.3, '#04070d')
    S.call(sx + 40, ty + 30, sx + 250, ty + 62, 'The town, cut into the ice a few kilometres down. Above it the ice stops the radiation entirely; around it the ice is building stone, insulation and water supply at once.', True)
    S.call(sx, top + 40, sx - 160, top + 70, 'Access shaft, melted with the reactor’s waste heat and lined against refreezing. Lifts run to the surface port.')
    S.rect(sx - 10, ty + 70, 20, 20, INK, 1.4); S.circle(sx, ty + 80, 5, RED, 1, RED)
    S.call(sx, ty + 80, sx - 200, ty + 140, 'Fission reactor: the only practical power under the ice, 780 million km from the Sun. Its heat keeps the town at room temperature and melts water.')
    S.line(sx, ty + 90, sx, top + ice * km, DIM, 1, '4 4'); S.rect(sx - 14, top + ice * km - 4, 28, 14, INK, 1.2, '#04070d')
    S.call(sx + 14, top + ice * km + 2, sx + 190, top + ice * km + 60, 'Ocean station at the base of the shell: a probe bore to sample the water without letting the town’s microbes in.')
    # depth scale
    S.line(700, top, 700, top + 140 * km, INK, 1.2)
    for d in range(0, 141, 20):
        y = top + d * km; S.line(694, y, 706, y, INK, 1); S.text(712, y + 4, f'{d} km', 10, DIM)
    S.dim(760, top, 760, top + ice * km, 'ICE 15–25 km', 0, INK)
    S.dim(760, top + ice * km, 760, top + (ice + ocean) * km, 'OCEAN ≈ 100 km', 0, INK)
    # --- B: pressures
    S.panel(870, 30, 500, 360, 'B', 'Pressure with depth (g = 1.315 m/s²)')
    rows = [('Under 1 km of ice', 920 * 1.315 * 1e3), ('Under 20 km of ice (the shell)', 920 * 1.315 * 20e3),
            ('Ocean floor (20 km ice + 100 km water)', 920 * 1.315 * 20e3 + 1030 * 1.315 * 100e3)]
    for i, (lab, pa) in enumerate(rows):
        y = 110 + i * 78
        S.text(892, y, lab, 11, DIM); S.text(892, y + 26, f'{pa / 1e6:,.1f} MPa  ·  {pa / 1e5:,.0f} bar', 16, INK)
    S.lines(892, 350, ['p = ρ g h. Ice 920 kg/m³, water ~1,030 kg/m³.', 'About 1.5× the pressure at the bottom of the Mariana Trench.'], 10.5)
    # --- C: why it is warm
    S.panel(870, 410, 500, 380, 'C', 'Why the ocean is liquid: tidal heating')
    jx, jy = 1110, 610
    S.circle(jx, jy, 36, INK, 1.4); S.text(jx, jy + 4, 'JUPITER', 9, DIM, 'middle', ls=.14)
    for r, name, per in ((72, 'IO 1.77 d', 1), (112, 'EUROPA 3.55 d', 2), (156, 'GANYMEDE 7.15 d', 4)):
        S.ellipse(jx, jy, r, r * 0.42, RED if per == 2 else DIM, 1.1 if per == 2 else .8, None if per == 2 else '3 4')
        S.text(jx, jy - r * 0.42 - 6, name, 9.5, RED if per == 2 else DIM, 'middle')
    S.ellipse(jx + 112, jy, 10, 8, RED, 1.4)
    S.lines(892, 728, ['Io, Europa and Ganymede orbit in step, 1 : 2 : 4. The pulls keep', 'Europa’s orbit slightly oval, so Jupiter flexes it every 3.55 days,', 'and the flexing heats it from inside.'], 10.5, INK)
    return S.svg(), S.calls


# ======================================================================= BP-06  the warp bubble
def warp():
    S = Sheet('BP-06', 'The Alcubierre warp bubble', 'R = 1, σ = 5')
    R, sig = 1.0, 5.0
    def f(r): return (math.tanh(sig * (r + R)) - math.tanh(sig * (r - R))) / (2 * math.tanh(sig * R))
    def df(r): return sig * ((1 / math.cosh(sig * (r + R)) ** 2) - (1 / math.cosh(sig * (r - R)) ** 2)) / (2 * math.tanh(sig * R))
    # --- A: the York time (expansion of space) over the plane through the ship: theta = v x/r df/dr
    S.panel(30, 30, 820, 520, 'A', 'Expansion of space around the ship (York time θ)')
    ox, oy, sc, hz = 440, 330, 120, 1500.0
    N = 70; L = 2.2
    def proj(x, y, z):   # oblique projection of the surface
        return ox + (x - y * 0.55) * sc, oy + (y * 0.32) * sc - z * hz / 8
    def th(x, y):
        r = math.hypot(x, y) or 1e-9; return x / r * df(r)
    for i in range(N + 1):
        x = -L + 2 * L * i / N
        pts = [proj(x, -L + 2 * L * j / N, th(x, -L + 2 * L * j / N) / 4) for j in range(N + 1)]
        S.path('M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts), INK if i % 5 == 0 else DIM, .7 if i % 5 == 0 else .45)
    for j in range(N + 1):
        y = -L + 2 * L * j / N
        pts = [proj(-L + 2 * L * i / N, y, th(-L + 2 * L * i / N, y) / 4) for i in range(N + 1)]
        S.path('M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts), DIM, .45 if j % 5 else .7)
    S.arrow(ox - 70, oy + 210, ox + 90, oy + 210, True); S.text(ox + 98, oy + 214, 'DIRECTION OF TRAVEL (+x)', 10, RED, ls=.1)
    S.call(*proj(-1.05, 0, th(-1.05, 0.0001) / 4), ox - 260, oy - 140, 'Behind the ship space expands (θ > 0)...', True)
    S.call(*proj(1.05, 0, th(1.05, 0.0001) / 4), ox + 230, oy + 120, '...and ahead of it space contracts (θ < 0). The ship sits in the flat middle and is carried along, feeling no acceleration.', True)
    S.lines(56, 520, ['θ = vₛ · (x − xₛ) / rₛ · df/drₛ , computed here for vₛ = 1, R = 1, σ = 5 (Alcubierre 1994).'], 11, INK)
    # --- B: negative energy density, in the plane containing the axis
    S.panel(870, 30, 500, 520, 'B', 'Where the negative energy must be')
    bx, by, bs = 1120, 290, 90
    import itertools
    n = 60
    for i, j in itertools.product(range(n), range(n)):
        x = -2.2 + 4.4 * (i + .5) / n; y = -2.2 + 4.4 * (j + .5) / n; r = math.hypot(x, y) or 1e-9
        rho = (y * y) / (r * r) * df(r) ** 2    # Alcubierre: T00 = -(c^4/8 pi G) v^2/4 * (y^2+z^2)/r^2 * (df/dr)^2
        a = min(1, rho / (sig * sig / 6))
        if a > 0.04: S.add(f'<rect x="{bx + x * bs - 3.3:.1f}" y="{by + y * bs - 3.3:.1f}" width="6.6" height="6.6" fill="{RED}" opacity="{a:.2f}"/>')
    S.path(f'M{bx - 20} {by} L{bx + 24} {by} M{bx + 10} {by - 6} L{bx + 24} {by} L{bx + 10} {by + 6}', INK, 1.6)
    S.circle(bx, by, R * bs, INK, .8, dash='4 4')
    S.call(bx, by - R * bs, bx + 120, by - 190, 'Negative energy density, concentrated in a ring (a torus, seen here in section) around the ship, at the bubble wall. Nothing known has negative energy density in bulk; quantum effects such as the Casimir effect give tiny amounts.', True)
    S.lines(892, 470, ['T⁰⁰ = −(c⁴/8πG) · vₛ² (y²+z²) / 4rₛ² · (df/drₛ)²', 'always negative, for any speed.'], 10.5, INK)
    # --- C: the shape function and the problems
    S.panel(30, 570, 620, 220, 'C', 'The bubble’s shape function f(r)')
    gx, gy, gw, gh = 70, 610, 540, 140
    S.line(gx, gy + gh, gx + gw, gy + gh, INK, 1); S.line(gx + gw / 2, gy, gx + gw / 2, gy + gh, FAINT, .8)
    pts = [(gx + (k / 200) * gw, gy + gh - f(abs(-2.5 + 5 * k / 200)) * gh) for k in range(201)]
    S.path('M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts), RED, 2)
    S.text(gx + gw / 2, gy + gh + 16, 'SHIP', 9.5, DIM, 'middle', ls=.14); S.text(gx + 4, gy + 10, 'f = 1 inside: carried with the bubble', 10, DIM)
    S.text(gx + gw - 4, gy + gh - 6, 'f = 0 far away: ordinary space', 10, DIM, 'end')
    S.box(670, 590, 700, 200, 'What stands in the way', [
        'Energy: the first estimates needed more than the mass-energy of the observable universe,',
        'all of it negative. Reshaped bubbles cut that by many orders of magnitude, but not to zero.',
        'Steering: the front wall is cut off from the ship inside; the crew cannot reach it',
        'to start, steer or stop the bubble.',
        'Causality: in principle a faster-than-light bubble could be used to send signals into the past.',
        'Allowed by the equations of general relativity; never shown to be buildable.'], red=False)
    return S.svg(), S.calls


SHEETS = {'dyson': dyson, 'belt': belt, 'mars': mars, 'earth': earth, 'europa': europa, 'warp': warp}


# ======================================================================= BP-07  the O'Neill cylinder
def oneill():
    S = Sheet('BP-07', 'Island Three: an O’Neill cylinder', '1 : 100,000 (A, B)')
    g = 9.80665
    # --- A: side elevation, 32 km by 8 km, mirrors open
    S.panel(30, 30, 860, 400, 'A', 'Side elevation, mirrors open')
    k = 13.0                                     # px per km
    x0, x1, cy, r = 190, 190 + 32 * k, 245, 4 * k
    S.rect(x0, cy - r, x1 - x0, 2 * r, INK, 1.4)
    for i in range(1, 32): S.line(x0 + i * k, cy - r, x0 + i * k, cy + r, FAINT, .5)
    S.rect(x0, cy - r * 0.5, x1 - x0, r, INK, .8, 'rgba(120,170,255,.08)')        # the window strip facing us (60 degrees: half the radius in elevation)
    al = math.radians(15)
    for sgn in (1, -1):                          # two of the three mirrors, seen edge on, hinged at the far (shade) end
        hx, hy = x0, cy - sgn * r
        ex, ey = hx + math.cos(al) * 32 * k, hy - sgn * math.sin(al) * 32 * k
        S.line(hx, hy, ex, ey, INK, 2)
    S.arrow(x1 + 160, cy, x1 + 20, cy, True); S.text(x1 + 40, cy - 10, 'SUNLIGHT', 10, RED, ls=.14)
    px = x0 + 20 * k; py = cy - r - math.tan(al) * (px - x0)                       # one ray: in along the axis, off the mirror, down through the window
    S.line(x1 + 150, py, px, py, RED, .8, dash='5 4')
    S.line(px, py, px - math.cos(2 * al) * 70, py + math.sin(2 * al) * 70, RED, .8, dash='5 4', arrow='ar')
    S.dim(x0, cy + r + 30, x1, cy + r + 30, '32 km', 0); S.dim(x0 - 34, cy - r, x0 - 34, cy + r, '8 km', 0)
    S.call(x0 + 18 * k, cy, x0 + 22 * k, 395, 'Window: one of three strips of glass in a steel frame, 60° wide, the whole length.')
    S.call(x0 + 2, cy - r, 80, 120, 'Mirror hinge at the end away from the Sun. Opening and closing the mirrors makes day and night and the seasons.', True)
    S.call(x1, cy, x1 + 70, 395, 'Sunward end: the axis points at the Sun, so sunlight runs parallel to it and only the mirrors turn it in.')
    # --- B: cross-section
    S.panel(910, 30, 460, 400, 'B', 'Section, looking sunward')
    bx, by, br = 1140, 240, 140
    for i in range(6):
        a0, a1 = math.radians(90 + i * 60), math.radians(150 + i * 60)
        p0 = (bx + br * math.cos(a0), by - br * math.sin(a0)); p1 = (bx + br * math.cos(a1), by - br * math.sin(a1))
        land = i % 2 == 0
        S.path(f'M{bx} {by} L{p0[0]:.1f} {p0[1]:.1f} A{br} {br} 0 0 0 {p1[0]:.1f} {p1[1]:.1f} Z', INK if land else DIM, 1 if land else .6, 'rgba(120,200,120,.10)' if land else 'rgba(120,170,255,.06)')
        am = (a0 + a1) / 2
        S.text(bx + br * 0.62 * math.cos(am), by - br * 0.62 * math.sin(am) + 4, 'LAND' if land else 'WINDOW', 9.5, INK if land else DIM, 'middle', ls=.12)
    S.path(f'M{bx + br + 18} {by - 40} A{br + 18} {br + 18} 0 0 1 {bx + br + 18 - 10} {by + 50}', RED, 1.4, arrow='ar')
    S.text(bx + br + 30, by + 4, 'ω', 14, RED)
    S.lines(930, 400, ['Floor gravity is centripetal, g = ω²r: it falls', 'to zero at the axis.'], 10.5, INK)
    # --- C: spin for gravity, computed
    S.panel(30, 450, 640, 340, 'C', 'Spin for 1 g, by radius')
    rows = []
    for rk in (0.1, 0.25, 0.5, 1, 2, 4, 8):
        rr = rk * 1000; w = math.sqrt(g / rr); T = 2 * math.pi / w; rpm = 60 / T
        rows.append((f'{rk:g} km', f'{rpm:.2f} rpm', f'{T:.0f} s a turn', f'rim {w * rr * 3.6:,.0f} km/h', 'too fast to be comfortable' if rpm > 2 else ''))
    for c, xx in enumerate((56, 150, 250, 370, 500)):
        S.text(xx, 486, ('RADIUS', 'SPIN', 'PERIOD', 'RIM SPEED', '')[c], 9.5, DIM, ls=.14)
        for i, rw in enumerate(rows): S.text(xx, 510 + i * 20, rw[c], 12 if c < 4 else 10.5, RED if (c == 4 or (c == 1 and rw[4])) else INK)
    S.lines(56, 670, ['ω = √(g/r). Most people adapt quickly below about 2 turns a minute;',
                      'above 4 many feel sick: the inner ear misreads head turns in a',
                      'spinning frame. Big is gentle: at 4 km radius Island Three',
                      'turns once every 127 s.'], 11, DIM)
    # --- D: Coriolis and the twin
    r0 = 4000 - 10; s_ = math.sqrt(4000 ** 2 - r0 ** 2); drift = 4000 * (s_ / r0 - math.atan(s_ / r0))
    S.box(690, 450, 680, 230, 'Living in a rotating frame (R = 4 km)', [
        f'A ball dropped from 10 m flies straight while the floor turns',
        f'under it: it lands {drift * 100:.0f} cm antispinward.',
        'Climbing towards the axis you lose weight: half at 2 km up,',
        'none at the hub. Run spinward and you weigh about 1% more.',
        f'Head to foot, 1.8 m: {1.8 / 4000 * 100:.3f}% less (on a 10 m wheel, 18%).',
        'Soil and rock behind the land, tonnes per m², stop most cosmic rays.',
        'Two cylinders turning opposite ways cancel each other’s gyroscopic',
        'stiffness, so the pair can be swung to keep facing the Sun.'])
    S.lines(690, 712, ['Design after Gerard K. O’Neill, “The Colonization of Space” (Physics Today, 1974) and',
                       'The High Frontier (1976). Material: lunar and asteroid rock, launched or mined in space.'], 10.5, DIM)
    return S.svg(), S.calls


# ======================================================================= BP-08  the space elevator
def elevator():
    S = Sheet('BP-08', 'The space elevator', 'LOG HEIGHT (A)')
    GM, R, w = 3.986004e14, 6.378137e6, 7.2921e-5
    rg = (GM / w ** 2) ** (1 / 3)
    # --- A: force on a kilogram of tether along its length
    S.panel(30, 30, 820, 500, 'A', 'Net pull on each kilogram, by height')
    gx, gy, gw, gh = 110, 80, 700, 380
    def X(km): return gx + (math.log10(km) - 2) / (math.log10(100000) - 2) * gw
    def Y(a): return gy + gh / 2 - a / 10 * (gh / 2)
    S.line(gx, Y(0), gx + gw, Y(0), INK, 1); S.line(gx, gy, gx, gy + gh, INK, 1)
    for km in (100, 1000, 10000, 35786, 100000):
        S.line(X(km), gy + gh, X(km), gy + gh + 6, INK, 1); S.text(X(km), gy + gh + 20, f'{km:,} km', 10, DIM, 'middle')
    for a in (-10, -5, 0, 5, 10):
        S.text(gx - 8, Y(a) + 4, f'{a:+d}' if a else '0', 10, DIM, 'end')
    S.text(gx - 60, gy - 10, 'm/s², DOWN +', 9.5, DIM, ls=.1)
    pts = []
    for i in range(301):
        km = 10 ** (2 + 3 * i / 300); r = R + km * 1000; a = GM / r ** 2 - w * w * r
        pts.append((X(km), Y(a)))
    S.path('M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts), RED, 2)
    S.call(X(35786), Y(0), X(35786) - 60, gy + 30, 'At 35,786 km gravity and the outward swing of the Earth’s turning cancel: geostationary orbit. Below, the tether hangs; above, it is flung outward.', True)
    S.call(X(100000), Y(GM / (R + 1e8) ** 2 - w * w * (R + 1e8)), X(100000) - 40, gy + gh - 50, 'The counterweight’s outward pull holds the whole line up. No compression anywhere: it is a hanging rope, both ways from the station.')
    S.text(gx + 6, Y(9.5) - 6, f'9.5 m/s² at 100 km (g = GM/r² − ω²r)', 10, DIM)
    # --- B: material and taper
    S.panel(870, 30, 500, 500, 'B', 'Taper the tether needs, safety factor 2')
    dPhi = GM / R - GM / rg - 0.5 * w * w * (rg * rg - R * R)
    mats = [('Steel wire', 5e9, 7900), ('Kevlar', 3.6e9, 1440), ('Zylon', 5.8e9, 1560), ('Carbon fibre T1100', 7e9, 1790), ('Nanotube, as tested', 63e9, 1300), ('Graphene, ideal', 130e9, 2260)]
    y = 90
    for nm, sg, rho in mats:
        tp = math.exp(dPhi * rho / (sg / 2))
        txt = f'×{tp:.1f}' if tp < 100 else f'×10^{math.log10(tp):.0f}'
        S.text(895, y, nm, 12, INK); S.text(1090, y, f'{sg / 1e9:g} GPa, {rho} kg/m³', 10.5, DIM); S.text(1345, y, txt, 12, RED if tp > 20 else INK, 'end', 600)
        y += 34
    S.lines(895, y + 20, ['A tether of constant stress must widen from the',
                          'ground to the station by exp(ρΔΦ/σ), where ΔΦ is the',
                          f'rotating-frame potential difference: {dPhi / 1e6:.1f} MJ/kg.',
                          'Steel and every fibre made today fail by many',
                          'orders of magnitude. Carbon nanotubes and graphene',
                          'would work, if they could be made kilometres long',
                          'without flaws. That is the whole problem.'], 11, DIM)
    # --- C: what a payload does if let go
    S.panel(30, 550, 820, 240, 'C', 'Let go at height h: where it goes')
    def fate(km):
        r = R + km * 1000; v = w * r; a = 1 / (2 / r - v * v / GM); return 2 * a - r
    lo, hi = 100.0, 35786.0
    for _ in range(60):
        m = (lo + hi) / 2
        if fate(m) < R + 100e3: lo = m
        else: hi = m
    crash = lo; esc = (2 ** (1 / 3) * rg - R) / 1000
    bx0, bx1, by = 70, 810, 660
    def BX(km): return bx0 + km / 100000 * (bx1 - bx0)
    S.rect(BX(0), by - 12, BX(crash) - BX(0), 24, RED, 1, 'rgba(255,42,42,.15)')
    S.rect(BX(crash), by - 12, BX(35786) - BX(crash), 24, INK, 1, 'rgba(120,170,255,.10)')
    S.rect(BX(35786), by - 12, BX(esc) - BX(35786), 24, INK, 1, 'rgba(120,170,255,.18)')
    S.rect(BX(esc), by - 12, BX(100000) - BX(esc), 24, RED, 1, 'rgba(255,42,42,.25)')
    S.text((BX(0) + BX(crash)) / 2, by + 4, 'FALLS AND BURNS', 9.5, RED, 'middle', ls=.1)
    S.text((BX(crash) + BX(35786)) / 2, by + 4, 'ORBITS', 9.5, INK, 'middle', ls=.1)
    S.text((BX(35786) + BX(esc)) / 2, by + 4, 'ORBITS', 9.5, INK, 'middle', ls=.1)
    S.text((BX(esc) + BX(100000)) / 2, by + 4, 'ESCAPES', 9.5, RED, 'middle', ls=.1)
    for i_, (km, lab) in enumerate(((crash, f'{crash:,.0f} km'), (35786, '35,786 km'), (esc, f'{esc:,.0f} km'))):
        S.line(BX(km), by - 22, BX(km), by + 22, INK, 1); S.text(BX(km), by + 38 + (i_ % 2) * 14, lab, 10, INK, 'middle')
    S.lines(56, 740, ['A payload keeps the sideways speed of its height, ωr. Low down that is too slow to orbit; at the top, 7.8 km/s,',
                      'it is far faster than escape speed there (2.7 km/s): a free sling to Mars, the asteroids, Jupiter.'], 11, DIM)
    S.box(870, 550, 500, 150, 'Climbing it', ['200 km/h: 7.5 days to the station.', 'Energy to lift 1 kg to GEO: about 48 MJ, 13 kWh,', 'paid in electricity, not in rocket fuel.', 'Anchor at sea on the equator: no hurricanes there,', 'and it can be moved out of the way of debris.'])
    return S.svg(), S.calls


# ======================================================================= BP-09  the tokamak
def tokamak():
    S = Sheet('BP-09', 'A tokamak, after ITER', '1 : 100 (A)')
    # --- A: poloidal section
    S.panel(30, 30, 640, 760, 'A', 'Section through one side')
    k = 40.0; ox, oy = 90, 420                    # px per metre; the machine's axis at ox
    def P(Rm, Zm): return ox + Rm * k, oy - Zm * k
    R0, a, kap, dl = 6.2, 2.0, 1.7, 0.33
    def dshape(s, n=120):
        pts = []
        for i in range(n + 1):
            th = 2 * math.pi * i / n
            pts.append(P(R0 + a * s * math.cos(th + dl * math.sin(th)), kap * a * s * math.sin(th)))
        return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + 'Z'
    S.line(ox, 60, ox, 780, FAINT, 1, dash='8 6'); S.text(ox + 4, 74, 'AXIS', 9, DIM, ls=.14)
    S.rect(*P(1.3, 6.2), 0.8 * k, 12.4 * k, INK, 1.2, 'rgba(180,120,80,.12)')                 # central solenoid
    S.path(dshape(2.05), INK, 1.2); S.path(dshape(2.3), INK, 1.2)                           # a toroidal field coil, as its D
    S.path(dshape(1.38), INK, 1.4); S.path(dshape(1.26), INK, .8)                            # vacuum vessel, double wall
    S.path(dshape(1.12), INK, 1.0, 'rgba(120,170,255,.05)')                                  # blanket face
    for s in (0.25, 0.5, 0.75): S.path(dshape(s), RED, .6, dash='3 4')                       # flux surfaces
    S.path(dshape(1.0), RED, 1.8, 'rgba(255,42,163,.10)')
    xp = P(R0 - a * dl * 0.9, -kap * a * 1.06)
    S.path(f'M{xp[0] - 40:.1f} {xp[1] + 46:.1f} L{xp[0]:.1f} {xp[1]:.1f} L{xp[0] + 50:.1f} {xp[1] + 44:.1f}', RED, 1.2)    # separatrix legs to the divertor
    S.rect(xp[0] - 60, xp[1] + 44, 130, 18, INK, 1, 'rgba(255,255,255,.06)')
    for Rm, Zm in ((4.3, 7.6), (8.4, 6.5), (12.0, 3.3), (12.0, -2.3), (8.4, -6.7), (4.3, -7.6)):
        c = P(Rm, Zm); S.rect(c[0] - 14, c[1] - 14, 28, 28, INK, 1, 'rgba(180,120,80,.15)')
    S.dim(*P(0, -6.0), *P(R0, -6.0), 'R₀ = 6.2 m', 0)
    S.dim(*P(R0, 0), *P(R0 + a, 0), 'a = 2.0 m', 0)
    S.dim(*P(R0 + 4.9, -kap * a), *P(R0 + 4.9, kap * a), 'κ = 1.7: 6.8 m tall', 0)
    S.call(*P(R0 + 0.6, 0.6), 520, 120, 'Plasma: deuterium and tritium at about 150 million °C, 830 m³, a ten-millionth of the density of air.', True)
    S.call(*P(1.7, 3.0), 160, 100, 'Central solenoid: a ramping current induces 15 MA in the plasma, which heats it and makes the poloidal field.')
    S.call(*P(R0 + a * 2.05, 2.0), 600, 330, 'Toroidal field coil (18): 5.3 T on the plasma axis, 11.8 T at the conductor, superconducting at 4 K.')
    S.call(*P(R0 + a * 1.12 * 0.95, -1.4), 600, 520, 'Blanket and vacuum vessel: catch the neutrons, which carry 80% of the energy, as heat. In a power plant the blanket breeds tritium: n + ⁶Li → T + ⁴He.')
    S.call(xp[0], xp[1] + 52, 300, 760, 'Divertor: the magnetic field leads the edge plasma down to tungsten targets, up to 10 MW/m².', True)
    S.call(*P(12.0, 3.3), 600, 230, 'Poloidal field coils (6): shape and position the plasma.')
    # --- B: the twisted field, plan
    S.panel(690, 30, 680, 330, 'B', 'Why the field twists')
    cx, cy = 900, 195
    S.ellipse(cx, cy, 150, 70, INK, 1.2); S.ellipse(cx, cy, 70, 30, INK, 1.2)
    pts = []
    for i in range(601):
        ph = 2 * math.pi * i / 600; th = 7 * ph                     # seven turns the short way per turn the long way
        Rr = 110 + 34 * math.cos(th); pts.append((cx + Rr * math.cos(ph), cy + 0.47 * Rr * math.sin(ph) - 26 * math.sin(th)))
    S.path('M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts), RED, .9)
    S.lines(1075, 80, ['Coils make a field the long way', 'round (toroidal). Alone, it lets', 'the plasma drift out: it is', 'stronger on the inside of the ring.', '',
                       'The plasma current adds a field', 'the short way round (poloidal).', 'Together the lines wind as helices', 'on nested surfaces, and particles', 'sample inside and outside equally.', '',
                       'Safety factor q: long-way turns', 'per short-way turn; about 1 at', 'the core, 3 at the edge.'], 11, DIM)
    # --- C: Lawson, computed from Bosch-Hale
    S.panel(690, 380, 680, 410, 'C', 'Ignition: the triple product needed')
    def sv(T):
        C = [1.17302e-9, 1.51361e-2, 7.51886e-2, 4.60643e-3, 1.35e-2, -1.0675e-4, 1.366e-5]; BG, mc2 = 34.3827, 1124656
        th = T / (1 - T * (C[1] + T * (C[3] + T * C[5])) / (1 + T * (C[2] + T * (C[4] + T * C[6])))); xi = (BG * BG / (4 * th)) ** (1 / 3)
        return C[0] * th * math.sqrt(xi / (mc2 * T ** 3)) * math.exp(-3 * xi) * 1e-6
    Ea = 3.52e3                                   # keV
    gx, gy, gw, gh = 760, 420, 560, 280
    def X(T): return gx + (math.log10(T) - math.log10(3)) / (math.log10(100) - math.log10(3)) * gw
    def Y(v): return gy + gh - (math.log10(v) - 20) / 3 * gh
    S.line(gx, gy + gh, gx + gw, gy + gh, INK); S.line(gx, gy, gx, gy + gh, INK)
    for T in (3, 5, 10, 20, 50, 100): S.text(X(T), gy + gh + 16, f'{T} keV', 9.5, DIM, 'middle')
    for e in (20, 21, 22, 23): S.text(gx - 6, Y(10 ** e) + 4, f'10^{e}', 9.5, DIM, 'end')
    pts, best = [], (1e99, 0)
    for i in range(200):
        T = 10 ** (math.log10(3) + i / 199 * (2 - math.log10(3))); ntt = 12 * T * T / (sv(T) * Ea)
        if ntt < best[0]: best = (ntt, T)
        if Y(ntt) > gy - 2: pts.append((X(T), Y(ntt)))
    S.path('M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts), RED, 2)
    iT, intt = 8.9, 1e20 * 8.9 * 3.4
    S.circle(X(iT), Y(intt), 5, INK, 1.4, INK)
    S.text(X(iT) + 10, Y(intt) - 8, 'ITER design point, Q = 10', 10, INK)
    S.text(X(best[1]), Y(best[0]) + 20, f'minimum ≈ {best[0] / 1e21:.1f} × 10²¹ at {best[1]:.0f} keV', 10, RED, 'middle')
    S.lines(712, 728, ['Ignition: heat from the alpha particles (3.5 MeV of each 17.6 MeV) equals the heat lost.',
                       'nTτ ≥ 12 T² / (⟨σv⟩ Eα), with ⟨σv⟩ from Bosch and Hale (1992). Losses to radiation ignored here.'], 10.5, DIM)
    return S.svg(), S.calls


# ======================================================================= BP-10  the world grid
def grid():
    S = Sheet('BP-10', 'A world grid', 'SCHEMATIC')
    # --- A: one HVDC link
    S.panel(30, 30, 1340, 300, 'A', 'One long link: high-voltage direct current')
    y = 170
    S.box(60, 110, 200, 120, 'Solar field', ['Desert, 2,000+ kWh/m²', 'a year of sunlight', 'AC from inverters'])
    S.box(330, 110, 220, 120, 'Rectifier station', ['AC to DC through', 'valves of thyristors', 'or IGBTs; ~0.7% lost'])
    S.box(870, 110, 220, 120, 'Inverter station', ['DC back to AC at the', 'grid’s frequency;', '~0.7% lost'])
    S.box(1140, 110, 200, 120, 'City grid', ['Night side: demand', 'met from the day side', 'of the planet'])
    S.arrow(260, y, 330, y); S.arrow(1090, y, 1140, y)
    S.line(550, y - 20, 870, y - 20, RED, 2.2); S.line(550, y + 20, 870, y + 20, INK, 2.2)
    S.text(710, y - 30, '+800 kV', 11, RED, 'middle'); S.text(710, y + 40, '−800 kV', 11, INK, 'middle')
    S.text(710, y + 4, 'THOUSANDS OF KM', 10, DIM, 'middle', ls=.14)
    S.lines(60, 270, ['Over long distances DC wins: no reactive power, no skin effect, two conductors instead of three, narrower towers.',
                      'Losses about 3.5% per 1,000 km at ±800 kV plus about 1.5% for the two stations. The longest built: Changji–Guquan, ±1,100 kV, about 3,300 km, 12 GW.'], 11, DIM)
    # --- B: the day, computed with the simulation's own model
    S.panel(30, 350, 820, 440, 'B', 'One equinox day: sunlight on the eight fields')
    SOL = [(24, 10), (23, 48), (27, 71), (41, 95), (33, -112), (-24, -69), (-24, 133), (-24, 21)]
    gx, gy, gw, gh = 90, 400, 720, 300
    S.line(gx, gy + gh, gx + gw, gy + gh, INK); S.line(gx, gy, gx, gy + gh, INK)
    def sun_at(lat, lon, utc):
        sl = -15 * (utc - 12); la, lo, dl = map(math.radians, (lat, lon, sl))
        return max(0.0, math.cos(la) * math.cos(lo - dl))
    tot = []
    for i in range(97):
        u = i / 4; s = sum(sun_at(la, lo, u) / (math.cos(math.radians(la)) / math.pi) for la, lo in SOL) / len(SOL); tot.append(s)
    for la, lo in SOL:
        pts = [(gx + i / 96 * gw, gy + gh - sun_at(la, lo, i / 4) / (math.cos(math.radians(la)) / math.pi) / len(SOL) * gh / 1.1) for i in range(97)]
        S.path('M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts), FAINT, .9)
    pts = [(gx + i / 96 * gw, gy + gh - tot[i] * gh / 3.4) for i in range(97)]
    S.path('M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts), RED, 2.2)
    S.line(gx, gy + gh - 1 * gh / 3.4, gx + gw, gy + gh - 1 * gh / 3.4, INK, 1, dash='6 5')
    for hcl in range(0, 25, 6): S.text(gx + hcl / 24 * gw, gy + gh + 16, f'{hcl:02d}:00 UTC', 9.5, DIM, 'middle')
    S.text(gx + gw - 4, gy + gh - gh / 3.4 - 8, 'AVERAGE', 9.5, INK, 'end', ls=.14)
    lo_, hi_ = min(tot), max(tot)
    S.lines(70, 745, [f'Red: the eight fields together, joined by the grid. It never falls below {lo_:.2f}× the average',
                      f'and peaks at {hi_:.2f}×: somewhere there is always day. Grey: each field alone, dark half the time.'], 11, DIM)
    # --- C: the arithmetic
    twh = 30900
    S.box(870, 350, 500, 440, 'How much desert', [
        f'World electricity, 2024: about {twh:,} TWh (Ember).',
        f'That is {twh / 8.766:,.0f} GW on average.',
        '',
        'A good desert gets about 2,200 kWh of sun per',
        'm² a year. Panels at 20% turn that into about',
        '440 kWh per m² of panel; spaced out against',
        'their own shadows, about 220 kWh per m² of land.',
        '',
        f'All of it from the Sun: {twh * 1e9 / 220 / 1e6:,.0f} km²,',
        f'a square {math.sqrt(twh * 1e9 / 220 / 1e6):.0f} km on a side. The Sahara is',
        '9.2 million km²: under 1.5% of it.',
        '',
        'What it takes besides: storage for the hours',
        'the grid cannot cover, the wires themselves,',
        'and the will to build across borders: which',
        'is what capital and its states cannot supply.'])
    return S.svg(), S.calls


SHEETS.update({'oneill': oneill, 'elevator': elevator, 'tokamak': tokamak, 'grid': grid})


# ======================================================================= the models: Capital II, Capital III, planning
def repro():
    S = Sheet('BP-M1', 'The reproduction schemes', 'LABOUR VALUES', 'TIA · MODELS')
    S.panel(30, 30, 820, 470, 'A', 'Expanded reproduction, year by year (Capital II, ch. 21)')
    c1, v1, c2, v2, e, a, k1, k2 = 4000.0, 1000.0, 1500.0, 750.0, 1.0, 0.5, 4.0, 2.0
    heads = ('YEAR', 'DEPARTMENT I', 'DEPARTMENT II', 'TOTAL')
    for i, h in enumerate(heads): S.text((60, 140, 450, 730)[i], 80, h, 9.5, DIM, ls=.14)
    for yr in range(1, 7):
        s1, s2 = e * v1, e * v2; x1, x2 = c1 + v1 + s1, c2 + v2 + s2
        yy = 106 + (yr - 1) * 30
        S.text(60, yy, str(yr), 12, INK); S.text(140, yy, f'{c1:,.0f}c + {v1:,.0f}v + {s1:,.0f}s = {x1:,.0f}', 12, INK)
        S.text(450, yy, f'{c2:,.0f}c + {v2:,.0f}v + {s2:,.0f}s = {x2:,.0f}', 12, INK); S.text(730, yy, f'{x1 + x2:,.0f}', 12, RED)
        acc = a * s1; dc1, dv1 = acc * k1 / (1 + k1), acc / (1 + k1); c2n = x1 - c1 - dc1; dc2 = c2n - c2; dv2 = dc2 / k2
        c1, v1, c2, v2 = c1 + dc1, v1 + dv1, c2n, v2 + dv2
    S.lines(60, 310, ['Department I makes means of production, II makes consumer goods. Each year I puts half its surplus value back',
                      'into production at its own composition (4 : 1); II takes as constant capital exactly what I has left over',
                      'after renewing and enlarging its own, and adds wage capital at 2 : 1. These are Marx’s own opening figures:',
                      'the second row matches his, and from then on both departments grow by 10% a year.',
                      '',
                      'Change any proportion and the balance breaks: I makes more means of production than II can pay for, or',
                      'fewer than II needs. Nothing in the market sets the proportions in advance. They are hit, when they are hit,',
                      'after the fact, through the gluts, bankruptcies and shortages that correct them.'], 11, DIM)
    S.panel(870, 30, 500, 470, 'B', 'What each department trades')
    S.box(900, 90, 190, 150, 'Department I', ['c  stays inside I:', '   machines for machines', 'v + s  sold to II', '   as means of production'])
    S.box(1150, 90, 190, 150, 'Department II', ['c  bought from I', 'v + s  stays inside II:', '   consumer goods for', '   its own workers, owners'])
    S.arrow(1090, 140, 1150, 140, True); S.arrow(1150, 200, 1090, 200)
    S.text(1120, 130, 'I(v+s)', 10, RED, 'middle'); S.text(1120, 222, 'IIc', 10, INK, 'middle')
    S.lines(900, 290, ['Simple reproduction, nothing saved:', '   I(v + s) = IIc', '', 'Expanded reproduction, growing:', '   I(v + s) > IIc', '',
                       'The surplus of I over what II', 'needs is the material for growth:', 'more machines, in both.'], 11.5, INK)
    S.panel(30, 520, 1340, 270, 'C', 'Why it matters')
    S.lines(60, 570, ['Marx built these schemes to show how the total social capital can reproduce itself at all: every product has to find',
                      'a buyer who needs it as a use-value and can pay for it as a value, in the right proportion, at the same time.',
                      '',
                      'Under capital the proportions come out of millions of separate decisions about profit, and are only enforced',
                      'afterwards. A planned economy keeps the same two departments and the same material balance, but sets the',
                      'proportions first: how much of this year’s labour goes to the means of production, and so to growth, and how',
                      'much to what people consume now. The simulation above lets you choose that share and watch the consequences.'], 11.5, DIM)
    return S.svg(), S.calls


def profit():
    import json as _j
    S = Sheet('BP-M2', 'The rate of profit', 'PER CENT', 'TIA · MODELS')
    S.panel(30, 30, 640, 420, 'A', 'The law, in one line (Capital III, ch. 13)')
    S.text(60, 100, 'r = s / (c + v) = (s/v) / (c/v + 1)', 20, INK, w=600)
    S.lines(60, 140, ['s: surplus value, the unpaid part of the working day', 'v: variable capital, wages', 'c: constant capital, machines, buildings, materials', '',
                      'Machines replace workers, so c grows faster than v. Only living', 'labour makes surplus value; so with s/v held still, the rate of', 'profit falls as c/v rises:'], 11.5, DIM)
    for i, k in enumerate((1, 2, 3, 4, 6, 8)):
        S.text(60 + i * 100, 320, f'c/v = {k}', 11, INK); S.text(60 + i * 100, 344, f'{100 / (k + 1):.1f}%', 15, RED, w=600)
    S.lines(60, 380, ['at s/v = 100%. A tendency, not a timetable: the same', 'process that raises c/v also works against it (panel B).'], 11, DIM)
    S.panel(690, 30, 680, 420, 'B', 'What works against it (Capital III, ch. 14)')
    S.lines(720, 90, ['1  More intense exploitation: longer or faster work', '   raises s/v.', '2  Wages pushed below the value of labour power.',
                      '3  Constant capital made cheaper: the same productivity', '   that adds machines makes each one cost less.',
                      '4  A relative surplus population: cheap labour keeps', '   labour-heavy industries alive.', '5  Foreign trade: cheaper inputs, higher returns abroad.',
                      '6  Share capital: railways and the like, content with', '   interest, stay out of the averaging of profit.', '',
                      'The model above has the first three as dials.'], 11.5, INK)
    D = _j.load(open(__import__('pathlib').Path(__file__).resolve().parent.parent / 'assets' / 'models' / 'us-profit-rate.json'))
    rows = D['rows']
    S.panel(30, 470, 1340, 320, 'C', 'The real rate: US nonfinancial corporations, 1946–2025')
    gx, gy, gw, gh = 90, 510, 820, 220
    S.line(gx, gy + gh, gx + gw, gy + gh, INK); S.line(gx, gy, gx, gy + gh, INK)
    X = lambda y: gx + (y - 1946) / 79 * gw; Y = lambda r: gy + gh - r / 16 * gh
    for p in (0, 4, 8, 12, 16): S.text(gx - 8, Y(p) + 4, f'{p}%', 9.5, DIM, 'end')
    for y in range(1950, 2030, 10): S.text(X(y), gy + gh + 16, str(y), 9.5, DIM, 'middle')
    S.path('M' + ' L'.join(f'{X(r[0]):.1f} {Y(r[3]):.1f}' for r in rows), RED, 1.8)
    for d0 in range(1950, 2030, 10):
        sub = [r[3] for r in rows if d0 <= r[0] < d0 + 10]
        if sub: m = sum(sub) / len(sub); S.line(X(max(d0, 1946)), Y(m), X(min(d0 + 10, 2025)), Y(m), INK, 1.2, dash='4 3')
    dec = [(d0, sum(r[3] for r in rows if d0 <= r[0] < d0 + 10) / max(1, len([r for r in rows if d0 <= r[0] < d0 + 10]))) for d0 in range(1950, 2030, 10)]
    S.lines(940, 520, ['Decade averages (dashed):'] + [f'{d}s   {m:.1f}%' for d, m in dec], 11.5, INK)
    S.lines(940, 700, ['Pre-tax profits with inventory and capital', 'consumption adjustments (BEA), over the year-', 'before fixed capital at current cost (Fed Z.1).'], 10, DIM)
    return S.svg(), S.calls


def plan():
    import numpy as _np, struct as _st
    S = Sheet('BP-M3', 'Planning by input-output', 'WIOD 2014', 'TIA · MODELS')
    root = __import__('pathlib').Path(__file__).resolve().parent.parent / 'assets' / 'models'
    meta = __import__('json').load(open(root / 'wiod2014.json')); b = open(root / 'wiod2014.bin', 'rb').read()
    n, nnz = _st.unpack('<2I', b[:8]); o = 16
    ptr = _np.frombuffer(b, '<u4', n + 1, o); o += (n + 1) * 4; col = _np.frombuffer(b, '<u2', nnz, o); o += nnz * 2; q = _np.frombuffer(b, '<u2', nnz, o); o += nnz * 2
    val = _np.exp(meta['lo'] + q / 65535 * (-meta['lo'])); f = _np.frombuffer(b, '<f4', 4 * n, o); y = f[:n].astype(float); xm = f[n:2 * n].astype(float)
    rows = _np.repeat(_np.arange(n), _np.diff(ptr))
    def Ax(x): return _np.bincount(rows, weights=val * x[col], minlength=n)
    S.panel(30, 30, 640, 360, 'A', 'One industry’s balance')
    S.text(60, 100, 'xᵢ = Σⱼ aᵢⱼ xⱼ + yᵢ', 22, INK, w=600)
    S.lines(60, 140, ['xᵢ  everything industry i must make', 'aᵢⱼ  how much of i goes into each dollar of j', 'yᵢ  what people finally want of i:', '     food, homes, care, investment', '',
                      'For the whole economy at once: x = Ax + y, so', 'x = (I − A)⁻¹ y. Choose y, and the plan for every', 'industry follows. Wassily Leontief built the first', 'such tables in the 1930s; Leonid Kantorovich worked', 'out how to choose between methods in 1939.'], 11.5, DIM)
    S.panel(690, 30, 680, 360, 'B', 'Rounds: what it takes to make what it takes')
    acc, x = [], y.copy(); tot = 0.0; full = xm.sum()
    for k in range(12): tot += x.sum(); acc.append(tot / full); x = Ax(x)
    gx, gy, gw, gh = 740, 80, 590, 220
    S.line(gx, gy + gh, gx + gw, gy + gh, INK); S.line(gx, gy, gx, gy + gh, INK)
    for k, a in enumerate(acc):
        bx = gx + 10 + k * 48; S.rect(bx, gy + gh - a * gh, 34, a * gh, RED if k == 0 else INK, 1, 'rgba(255,42,42,.25)' if k == 0 else 'rgba(120,170,255,.12)')
        S.text(bx + 17, gy + gh + 16, str(k), 10, DIM, 'middle')
        if k < 5: S.text(bx + 17, gy + gh - a * gh - 6, f'{a * 100:.0f}%', 10, INK, 'middle')
    S.lines(712, 335, ['Round 0 is final demand; round 1 the inputs it needs; round 2 their inputs.',
                       'Bars: share of world output covered after each round, on the real 2014 table.',
                       'Each industry buys under a dollar of inputs per dollar made, so the sum converges.'], 10.5, DIM)
    S.panel(30, 410, 1340, 380, 'C', 'The size of the problem')
    S.lines(60, 460, [f'Industries: 44 economies × 56 industries = {n:,}.     Input coefficients kept: {nnz:,} (those above 0.05%).',
                      f'One round costs about {2 * nnz / 1e6:.1f} million multiplications and additions; the plan needs a few dozen rounds.',
                      'A phone does that in well under a second. The page you are on solves the world economy every time you move a dial.',
                      '',
                      'What the table cannot tell you: which methods to choose, what people want, what the planet can bear. Those are',
                      'decisions, and they belong to the people who do the work. The arithmetic was never the obstacle; ownership is.',
                      '',
                      'Data: World Input-Output Database, 2016 release, year 2014 (Timmer, Dietzenbacher, Los, Stehrer and de Vries; CC BY 4.0).',
                      'Values in US dollars at 2014 prices: a stand-in for the labour time a real plan would count.'], 11.5, INK, 1.7)
    return S.svg(), S.calls


SHEETS.update({'m-repro': repro, 'm-profit': profit, 'm-plan': plan})


def prices():
    S = Sheet('BP-M4', 'Values into prices of production', 'LABOUR VALUES', 'TIA · MODELS')
    caps = [('I', 80, 20, 50), ('II', 70, 30, 51), ('III', 60, 40, 51), ('IV', 85, 15, 40), ('V', 95, 5, 10)]
    S.panel(30, 30, 1340, 400, 'A', 'Marx’s table, recomputed (Capital III, ch. 9): five capitals of 100, s/v = 100%')
    heads = ['CAPITAL', 'c + v', 's', 'c USED UP', 'VALUE', 'COST PRICE', 'PROFIT AT 22%', 'PRICE', 'PRICE − VALUE']
    xs = [60, 190, 330, 420, 560, 680, 820, 980, 1110]
    for x, h in zip(xs, heads): S.text(x, 84, h, 9.5, DIM, ls=.14)
    rbar = sum(v for _, c, v, _ in caps) / 500
    for i, (n, c, v, cu) in enumerate(caps):
        y = 116 + i * 34; s = v; val = cu + v + s; cost = cu + v; pp = cost + rbar * 100
        for x, t, col in zip(xs, [n, f'{c}c + {v}v', f'{s}', f'{cu}', f'{val}', f'{cost}', f'{rbar * 100:.0f}', f'{pp:.0f}', f'{pp - val:+.0f}'],
                             [INK] * 8 + [RED if pp < val else '#34CFB0']):
            S.text(x, y, t, 13, col)
    S.line(60, 292, 1330, 292, FAINT)
    S.text(60, 318, 'Total', 13, INK); S.text(330, 318, '110', 13, INK); S.text(560, 318, '422', 13, INK); S.text(820, 318, '110', 13, INK); S.text(980, 318, '422', 13, INK); S.text(1110, 318, '0', 13, INK)
    S.lines(60, 352, ['Competition moves capital towards higher profit until every capital of the same size earns the same: 110 / 500 = 22%. Each good then sells at its cost',
                      'price plus that average profit. The labour-heavy capitals (III, II) sell below value; the machine-heavy ones (V, IV) above. Totals do not change.'], 11, DIM)
    S.panel(30, 450, 660, 340, 'B', 'Why it matters')
    S.lines(60, 500, ['Prices are not values, and never were meant to be. But the', 'surplus value that profit shares out is still made only by', 'the labour employed. Capitals that employ few workers', 'live on surplus value pumped from those that employ many.', '',
                      'So the rate of profit is a social average. It falls for', 'everyone when the composition of capital rises anywhere.'], 11.5, INK)
    S.panel(710, 450, 660, 340, 'C', 'The argument since')
    S.lines(740, 500, ['Marx kept the inputs of each capital at their values while', 'turning its output into a price. Ladislaus von Bortkiewicz', '(1907) pointed out that inputs should be priced too; done', 'that way, total price and total value cannot both equal their', 'counterparts at once.', '',
                       'The debate has run for more than a century. This model', 'reproduces Marx’s own procedure, step by step.'], 11.5, DIM)
    return S.svg(), S.calls


def workday():
    S = Sheet('BP-M5', 'The working day', 'HOURS', 'TIA · MODELS')
    S.panel(30, 30, 1340, 330, 'A', 'One day, divided (Capital I, parts 3 to 5)')
    x0, w, y = 80, 1240, 120; u = w / 12
    S.rect(x0, y, 4.5 * u, 60, INK, 1, 'rgba(90,130,200,.45)'); S.rect(x0 + 4.5 * u, y, 3.5 * u, 60, RED, 1, 'rgba(255,42,42,.35)')
    S.text(x0 + 2.25 * u, y + 36, 'NECESSARY: 4.5 h', 12, INK, 'middle'); S.text(x0 + 6.25 * u, y + 36, 'SURPLUS: 3.5 h', 12, RED, 'middle')
    for h in range(0, 13): S.line(x0 + h * u, y + 60, x0 + h * u, y + 68, DIM); S.text(x0 + h * u, y + 84, f'{h}', 10, DIM, 'middle')
    S.lines(80, 250, ['Necessary labour reproduces the value of the wage; the rest of the day is surplus labour, unpaid. s/v = surplus ÷ necessary.',
                      'The split shown is an 8-hour day with the US wage share of 2023 (56.8% of GDP, Penn World Table): 0.568 × 8 = 4.5 hours.',
                      'The wage share includes the pay of managers, so the real split for most workers is worse.'], 11, DIM)
    S.panel(30, 380, 660, 410, 'B', 'Two roads to more surplus value')
    S.lines(60, 430, ['Absolute surplus value: lengthen the day, or work it', 'harder. The wage stays, the unpaid part grows.', '',
                      'Relative surplus value: make the things workers live', 'on more cheaply. The day stays, the hours needed to', 'cover the wage shrink. This is what machinery does,', 'and why rising productivity does not shorten the day', 'by itself.'], 12, INK)
    S.panel(710, 380, 660, 410, 'C', 'The fight over the day')
    S.lines(740, 430, ['1847  Britain’s Ten Hours Act limits the day of', '      women and young workers in textile mills.', '1866  The First International demands eight hours.', '1886  May Day: the eight-hour strike in the United States.',
                       '1919  ILO Convention No. 1: 8 hours, 48 a week.', '1938  US Fair Labor Standards Act; 40 hours from 1940.', '', 'Every hour was won by struggle, never by productivity.'], 12, INK)
    return S.svg(), S.calls


def goodwin():
    S = Sheet('BP-M6', 'The growth cycle', 'SHARES OF OUTPUT', 'TIA · MODELS')
    S.panel(30, 30, 660, 420, 'A', 'The model (Goodwin, 1967)')
    S.lines(60, 90, ['u  wages as a share of output', 'e  employment rate', '', 'du/dt = u · (ρe − γ − α)      wages rise faster when jobs are plenty',
                     'de/dt = e · (sₚ(1 − u)/σ − α − β)   profit reinvested makes jobs', '', 'α  productivity growth, 2% a year', 'β  labour-force growth, 1% a year',
                     'σ  capital per unit of output', 'sₚ share of profit reinvested', 'ρ  how strongly wages answer employment'], 12, INK)
    S.panel(710, 30, 660, 420, 'B', 'At rest, and around it')
    S.lines(740, 90, ['Employment at rest:  e* = (γ + α)/ρ, set here to 94%,', 'the US average since 1950.', '', 'Wage share at rest:  u* = 1 − σ(α + β)/sₚ',
                      'With σ = 3 and sₚ = 24%: u* = 62.5%; the US average', 'since 1950 is 61.7%.', '',
                      'Away from rest the economy circles it for ever: high', 'employment lifts wages, wages eat profit, investment', 'slows, jobs go, wages fall, profit recovers. Class', 'struggle as a cycle, not an accident.'], 12, INK)
    S.panel(30, 470, 1340, 320, 'C', 'The data and its limits')
    S.lines(60, 520, ['Wage share: Penn World Table 11.0, share of labour compensation in GDP, United States, 1950–2023 (via FRED).',
                      'Employment: 1 minus the BLS unemployment rate, annual average of monthly figures (via FRED).',
                      '',
                      'The US path does loop the way the model turns, in several cycles (the late 1960s, the early 1980s, 2000, 2009), but it also drifts down:',
                      'the wage share has fallen by about eight points since 1970. The model has no place for that drift, which came from outside it: defeated strikes, offshoring,',
                      'weaker unions. Goodwin’s cycle shows the mechanism; the drift shows who has been winning.'], 11.5, DIM)
    return S.svg(), S.calls


SHEETS.update({'m-prices': prices, 'm-day': workday, 'm-goodwin': goodwin})


# ---------------------------------------------------------------- futures, set three
VIRA = [(40, 417.6, 3.501), (44, 388.2, 2.274), (48, 357.6, 1.406), (50, 350.5, 1.066), (52, 341.2, 0.798), (54, 320.4, 0.588),
        (56, 299.9, 0.424), (58, 278.9, 0.299), (60, 262.8, 0.236), (64, 248.0, 0.135), (70, 229.8, 0.037)]


def venus():
    S = Sheet('BP-11', 'A floating city on Venus', 'SCHEMATIC')
    # --- A: the atmosphere, temperature and pressure against height
    S.panel(30, 30, 640, 760, 'A', 'The air of Venus, 40–70 km (VIRA)')
    gx, gy, gw, gh = 100, 90, 520, 600
    S.line(gx, gy + gh, gx + gw, gy + gh, INK); S.line(gx, gy, gx, gy + gh, INK)
    def Y(a): return gy + gh - (a - 40) / 30 * gh
    def XT(T): return gx + (T - 220) / 220 * gw
    for a in range(40, 71, 5): S.text(gx - 10, Y(a) + 4, f'{a} km', 10, DIM, 'end')
    for T in (250, 300, 350, 400): S.text(XT(T), gy + gh + 16, f'{T - 273:.0f} °C', 10, DIM, 'middle')
    S.rect(gx, Y(56), gw, Y(50) - Y(56), 'none', 0, 'rgba(255,42,42,.10)')
    S.path('M' + ' L'.join(f'{XT(T):.1f} {Y(a):.1f}' for a, T, P in VIRA), RED, 2.2)
    S.path('M' + ' L'.join(f'{gx + P / 3.6 * gw:.1f} {Y(a):.1f}' for a, T, P in VIRA), INK, 1.6, dash='6 4')
    S.text(XT(415) - 6, Y(41.5), 'TEMPERATURE', 10, RED, 'end', ls=.14); S.text(gx + 3.3 / 3.6 * gw - 6, Y(40.6), 'PRESSURE (0–3.6 bar)', 10, INK, 'end', ls=.14)
    S.text(gx + gw - 8, Y(53.4), 'THE BAND TO LIVE IN', 10, RED, 'end', ls=.14)
    S.lines(gx, gy + gh + 44, ['Between 50 and 56 km: about 1.07 to 0.42 bar and 77 to 27 °C.', 'The surface below: about 465 °C and 92 bar.'], 11, DIM)
    # --- B: why it floats
    T, P = 320.4, 0.588e5
    rc, ra = P * 0.04401 / (8.314 * T), P * 0.02897 / (8.314 * T)
    S.panel(700, 30, 670, 420, 'B', 'Why breathable air floats there')
    cx, cy, r = 880, 250, 120
    S.ellipse(cx, cy, r, r * 0.82, INK, 1.6)
    for k in range(-2, 3): S.ellipse(cx, cy, r * abs(math.cos(k * 0.5)), r * 0.82, FAINT, .8)
    S.rect(cx - 60, cy + r * 0.82 + 22, 120, 16, INK, 1.2); S.line(cx - 40, cy + r * 0.82 - 4, cx - 40, cy + r * 0.82 + 22, FAINT); S.line(cx + 40, cy + r * 0.82 - 4, cx + 40, cy + r * 0.82 + 22, FAINT)
    S.call(cx + r * 0.7, cy - r * 0.45, cx + r + 40, cy - r * 0.8, 'Envelope: the living space and the lifting gas at once. Air at the pressure outside, so a tear leaks slowly, it does not burst', True)
    S.call(cx, cy + r * 0.82 + 30, cx - r - 30, cy + r * 0.82 + 50, 'The town deck, hung under the envelope; acid-proof skins of fluoropolymer')
    S.lines(1060, 110, ['At 54 km (320 K, 0.59 bar):', f'CO₂ outside   {rc:.3f} kg/m³', f'air inside    {ra:.3f} kg/m³', f'lift          {rc - ra:.3f} kg/m³', '',
                        'On Earth, helium lifts', 'about 1.06 kg/m³ at sea level.', 'Here plain air does a third', 'of that, and you can breathe it.'], 11.5, INK)
    # --- C: sizing
    S.box(700, 470, 670, 320, 'Sizing a town', [
        f'Mass to float: 100,000 t (structure, people, soil, water).',
        f'Volume needed: 1e8 kg ÷ {rc - ra:.3f} kg/m³ = {1e8 / (rc - ra) / 1e6:,.0f} million m³.',
        f'As a sphere: {2 * (3 * 1e8 / (rc - ra) / (4 * math.pi)) ** (1 / 3):,.0f} m across. Volume grows with the cube of size,',
        'skin only with the square: big envelopes lift more per kilogram of skin.',
        '',
        'Gravity 8.87 m/s², 0.9 of Earth’s.',
        'Sunlight at Venus: about 2,600 W/m², and the clouds below reflect much of it up.',
        'Wind at this height: about 70 m/s, round the planet in some six Earth days,',
        'so the town sees day and night in turn, not Venus’s 117-day solar day.',
        'Air outside gives carbon, oxygen, nitrogen and sulphur; water must be wrung',
        'from the sulphuric acid in the clouds.'])
    return S.svg(), S.calls


def moon():
    S = Sheet('BP-12', 'A Moon base and its mass driver', 'SCHEMATIC')
    GM, R = 4.9048695e12, 1737400
    vo, ve = math.sqrt(GM / R), math.sqrt(2 * GM / R)
    # --- A: the track
    S.panel(30, 30, 1340, 300, 'A', 'The mass driver: a linear motor')
    y = 190
    S.line(80, y, 1080, y, INK, 2.4)
    for i in range(41): x = 80 + i * 25; S.rect(x - 6, y - 22, 12, 44, FAINT if i % 2 else INK, 1)
    S.rect(140, y - 12, 34, 24, RED, 1.4, 'rgba(255,42,42,.25)'); S.arrow(180, y, 260, y, True)
    S.call(157, y - 12, 200, 90, 'Bucket: a carrier with superconducting or aluminium coils, holding the cargo; it is braked at the end and sent back', True)
    S.call(380, y - 22, 430, 90, 'Drive coils, switched on in turn just ahead of the bucket: each one pulls it forward')
    S.line(1080, y, 1340, y - 70, RED, 1.6, dash='6 5'); S.text(1335, y - 80, 'CARGO LEAVES', 10, RED, 'end', ls=.14)
    S.dim(80, y + 40, 1080, y + 40, 'L = 10 km at 30 g', 12)
    a, L = 30 * 9.80665, 10000; v = math.sqrt(2 * a * L)
    S.lines(80, 290, [f'v² = 2aL → v = √(2 × {a:.0f} m/s² × {L:,} m) = {v / 1000:.2f} km/s, reached in {v / a:.1f} s.',
                      f'Lunar orbit needs {vo / 1000:.2f} km/s at the surface; escape needs {ve / 1000:.2f} km/s. No air, so no heat shield.'], 11, DIM)
    # --- B: speeds and fates
    S.panel(30, 350, 660, 440, 'B', 'What happens at each exit speed')
    cx, cy, rr = 330, 600, 110
    S.circle(cx, cy, rr, INK, 1.6, 'rgba(200,220,255,.05)')
    S.ellipse(cx + 40, cy, rr + 40, rr * 0.9, DIM, 1, dash='5 4')
    S.circle(cx, cy, rr + 18, INK, 1)
    S.path(f'M{cx} {cy - rr} C{cx + 200} {cy - rr - 20} {cx + 280} {cy - rr - 100} {cx + 320} {cy - rr - 170}', RED, 1.6)
    S.path(f'M{cx} {cy - rr} Q{cx + 60} {cy - rr - 30} {cx + 95} {cy - 60}', DIM, 1.2)
    S.text(cx + 100, cy - 52, f'< {vo / 1000:.2f} km/s: FALLS BACK', 10, DIM, ls=.1)
    S.text(cx - rr - 26, cy + rr + 40, f'{vo / 1000:.2f}–{ve / 1000:.2f} km/s: LUNAR ORBIT', 10, INK, ls=.1)
    S.text(cx + 320, cy - rr - 180, f'> {ve / 1000:.2f} km/s: ESCAPES', 10, RED, 'end', ls=.1)
    S.lines(60, 760, ['A purely ballistic shot that falls short of escape comes back round to hit the ground or the track:', 'it needs a small kick at the high point, or a catcher in orbit.'], 11, DIM)
    # --- C: energy
    em, ee = GM / R, 6.6743e-11 * 5.972e24 / 6.371e6
    S.box(720, 350, 650, 440, 'Energy and power', [
        f'To leave the Moon: GM/R = {em / 1e6:.2f} MJ per kg ({em / 3.6e6:.2f} kWh).',
        f'To leave the Earth: {ee / 1e6:.1f} MJ per kg, {ee / em:.0f} times as much,',
        'and a rocket spends most of its mass on the fuel to do it.',
        '',
        f'At 80% efficiency a kilogram costs {em / 0.8 / 3.6e6:.2f} kWh from the grid.',
        f'100,000 t a year: {1e8 * em / 0.8 / 3.156e7 / 1e6:.0f} MW on average, but in pulses: storage',
        'banks charge between shots and fire the coils in a few seconds.',
        '',
        'Power from the poles: crater rims there see the Sun most of the year,',
        'and the crater floors beside them, never lit, hold ice (LCROSS, 2009).',
        'Regolith gives oxygen (about 40% by mass), silicon, iron, aluminium',
        'and titanium; ice gives water, air and rocket fuel.'])
    return S.svg(), S.calls


def sahara_bp():
    S = Sheet('BP-13', 'Greening the Sahara', 'SCHEMATIC')
    # --- A: the chain from sea to forest
    S.panel(30, 30, 1340, 300, 'A', 'From the sea to the forest')
    y = 120
    S.box(60, y, 200, 150, 'Intake', ['Seawater, offshore,', 'screened for fish', 'and drawn in slowly'])
    S.box(310, y, 230, 150, 'Reverse osmosis', ['Pushed at 55–80 bar', 'through membranes;', '~45% comes out fresh,', '3–4 kWh per m³'], True)
    S.box(590, y, 230, 150, 'Pumping inland', ['Lift to ~400 m,', 'hundreds of km of', 'buried pipe;', 'about 2 kWh per m³'])
    S.box(870, y, 230, 150, 'Oasis', ['Drip irrigation,', 'windbreaks first,', 'then orchards, fields', 'and dryland forest'])
    S.box(1150, y, 190, 150, 'Brine', ['Back to sea through', 'diffusers, spread', 'thin, away from', 'reefs and shallows'])
    S.arrow(260, y + 75, 310, y + 75); S.arrow(540, y + 75, 590, y + 75); S.arrow(820, y + 75, 870, y + 75)
    S.path(f'M425 {y + 150} C425 {y + 190} 1245 {y + 190} 1245 {y + 150}', DIM, 1.1, dash='5 4', arrow='ad')
    S.text(835, y + 200, 'THE SALT GOES BACK', 10, DIM, 'middle', ls=.14)
    # --- B: the arithmetic, for 200 km³ a year
    w = 200e9; e_desal, e_pump = 3.5, 1000 * 9.81 * 400 / 0.8 / 3.6e6 + 0.1 * 7
    twh = w * (e_desal + e_pump) / 1e9
    S.box(30, 350, 660, 440, 'The arithmetic, for 200 km³ a year', [
        f'Water: 200 km³ a year, {200 / 84:.1f} times the Nile at Aswan,',
        f'{200 / 36:.1f} times all the world’s desalination today.',
        '',
        f'Desalination: {e_desal} kWh/m³.  Pumping: lift to 400 m at 80% is',
        f'{1000 * 9.81 * 400 / 0.8 / 3.6e6:.2f} kWh/m³, plus 0.7 for 700 km of pipe. Total {e_desal + e_pump:.2f} kWh/m³.',
        f'Electricity: {twh:,.0f} TWh a year, {twh * 1000 / 8766:,.0f} GW on average.',
        f'Solar land at 220 kWh/m² a year: {twh * 1e9 / 220 / 1e6:,.0f} km².',
        '',
        'Irrigated at one metre a year (10,000 m³ per hectare):',
        f'{w / 1e6:,.0f} km², {w / 1e6 / 9.2e6 * 100:.1f}% of the Sahara, about the size of Senegal.',
        f'Growing forest at an assumed 5.5 t CO₂ per hectare a year draws',
        f'down {w / 1e6 * 100 * 5.5 / 1e6:,.0f} million t of CO₂ a year.'])
    # --- C: a green Sahara before
    S.panel(720, 350, 650, 440, 'C', 'The Sahara has been green before')
    gx, gy, gw, gh = 780, 420, 540, 230
    S.line(gx, gy + gh, gx + gw, gy + gh, INK); S.line(gx, gy, gx, gy + gh, INK)
    pts = []
    for i in range(121):
        ka = 15 - i * 0.125
        g = 1 / (1 + math.exp(-(ka - 5.2) * 3.2)) * (1 - 1 / (1 + math.exp(-(ka - 11.2) * 3.0)))
        pts.append((gx + i / 120 * gw, gy + gh - g * gh * 0.85))
    S.path('M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts), RED, 2.2)
    for ka in (15, 12, 9, 6, 3, 0): S.text(gx + (15 - ka) / 15 * gw, gy + gh + 16, f'{ka}k years ago' if ka else 'now', 9.5, DIM, 'middle')
    S.text(gx + 6, gy + 14, 'GREEN (SCHEMATIC)', 10, RED, ls=.14)
    S.lines(gx - 30, 700, ['The African Humid Period: about 11,000 to 5,000 years ago a shift in the Earth’s orbit', 'brought the monsoon north. Lakes, grassland, cattle; Lake Chad was a sea.',
                           'Its end was fast. What people plant now would have to be watered, not rained on.'], 11, DIM)
    return S.svg(), S.calls


def rail():
    S = Sheet('BP-14', 'World high-speed rail', 'SCHEMATIC')
    # --- A: the track and the train
    S.panel(30, 30, 1340, 300, 'A', 'A high-speed line')
    y = 210
    S.line(60, y + 40, 1340, y + 40, INK, 1.2)
    S.path(f'M120 {y} L760 {y} Q820 {y} 840 {y + 18} L840 {y + 30} L120 {y + 30} Z', INK, 1.6)
    for i in range(7): S.rect(150 + i * 90, y + 6, 60, 10, FAINT, 1)
    for x in (160, 220, 380, 440, 600, 660): S.circle(x, y + 34, 6, INK, 1.2)
    S.line(80, y - 40, 1300, y - 40, DIM, 1); S.line(480, y - 40, 500, y, DIM, 1.2); S.line(500, y, 520, y - 40, DIM, 1.2)
    S.call(500, y - 40, 560, 80, 'Overhead line: 25 kV AC from the grid; a train draws around 10–20 MW at full speed')
    S.call(820, y + 10, 900, 100, 'Nose shaped against the pressure wave in tunnels; above about 250 km/h air drag is most of the energy', True)
    S.call(380, y + 34, 300, 100, 'Slab or ballast track built to gentle curves: radius 7 km and more at 350 km/h')
    S.lines(60, 300, ['Steel wheel on steel rail: about a tenth of the rolling resistance of a tyre on a road. Maglev floats on magnets and goes faster, at more energy per seat.'], 11, DIM)
    # --- B: energy per passenger against speed
    S.panel(30, 350, 660, 440, 'B', 'Energy per passenger-km against speed')
    gx, gy, gw, gh = 100, 410, 540, 300
    S.line(gx, gy + gh, gx + gw, gy + gh, INK); S.line(gx, gy, gx, gy + gh, INK)
    def X(v): return gx + (v - 100) / 500 * gw
    def Yk(e): return gy + gh - e / 0.5 * gh
    pts = [(X(v), Yk(0.03 + 0.05 * (v / 300) ** 2)) for v in range(100, 601, 10)]
    S.path('M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts), RED, 2.2)
    S.line(gx, Yk(0.4), gx + gw, Yk(0.4), INK, 1.2, dash='6 5'); S.text(gx + gw - 4, Yk(0.4) - 8, 'JET, IN FUEL ≈ 0.4 kWh', 10, INK, 'end', ls=.12)
    for v in (100, 200, 300, 400, 500, 600): S.text(X(v), gy + gh + 16, f'{v} km/h', 9.5, DIM, 'middle')
    for e in (0, 0.1, 0.2, 0.3, 0.4, 0.5): S.text(gx - 8, Yk(e) + 4, f'{e:.1f}', 9.5, DIM, 'end')
    S.lines(gx, gy + gh + 44, ['The model on the page: 0.03 kWh plus 0.05 × (v/300 km/h)², per passenger-km.', 'Real trains vary with load, stops and terrain.'], 11, DIM)
    # --- C: the network
    S.box(720, 350, 650, 440, 'The network on the page', [
        'Seven lines, 50 cities, about 69,000 km of track:',
        'Lisbon–Paris–Moscow–Beijing–Singapore; London–Paris;',
        'Berlin–Istanbul–Tehran–Delhi–Kunming–Guangzhou;',
        'Ankara–Cairo–Nairobi–Cape Town; Madrid–Dakar–Lagos;',
        'Vancouver–Los Angeles–Chicago–New York;',
        'Dallas–Mexico City–Bogotá–Santiago–São Paulo.',
        '',
        'New tunnels: Gibraltar (about 40 km, a sea floor deeper than the',
        'Channel’s) and the Darién, the one gap in the Americas’ roads.',
        '',
        'For scale: China built about 48,000 km of high-speed line',
        'from 2008 to 2024. Beijing–Shanghai, 1,318 km, takes about 4½ h.',
        'Japan’s maglev reached 603 km/h on test in 2015.'])
    return S.svg(), S.calls


SHEETS.update({'venus': venus, 'moon': moon, 'sahara': sahara_bp, 'rail': rail})
