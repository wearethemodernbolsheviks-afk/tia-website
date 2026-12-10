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
    def __init__(self, code, title, scale='NOT TO SCALE'):
        self.code, self.title, self.scale, self.o, self.calls = code, title, scale, [], []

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
             f'<text x="{x + 302}" y="{y + 46}" font-size="9" fill="{DIM}" letter-spacing=".14em">DRAWN</text><text x="{x + 302}" y="{y + 66}" font-size="11" fill="{INK}">TIA · FUTURES</text>']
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
