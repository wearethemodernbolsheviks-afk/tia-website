"""The TIA-3 build guide page (/experiments/drone/). Imported by build_archive.py."""
import json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RED = '#FF2A2A'

# what to buy: [part, what to look for, grams each, how many fly, low $, high $, how many to buy, price unit, who pays]
BOM = [
    ['Motors', '1404 size, 3000–3800 KV for 4S batteries, M2 screws on a 9 mm square', 11, 4, 12, 18, 4, ' each', 'drone'],
    ['Flight controller and ESC', 'All-in-one (AIO) board, 20 × 20 mm or 25.5 × 25.5 mm, F4 or F7, that runs INAV, with a barometer', 8, 1, 40, 70, 1, '', 'drone'],
    ['Receiver', 'ExpressLRS 2.4 GHz, small ceramic-antenna type (or built into the AIO board)', 2, 1, 10, 16, 1, '', 'drone'],
    ['GPS and compass', 'M10 GPS module with a built-in compass (QMC5883 or similar), about 18 × 18 mm', 6, 1, 15, 28, 1, '', 'drone'],
    ['Camera system', 'A digital FPV camera and transmitter that records HD video on board, 19 mm camera; or an analog camera plus a light action camera', 20, 1, 60, 200, 1, '', 'drone'],
    ['Propellers', '3.5-inch, three blades, 1.5 mm shaft fitting for your motors. Buy five sets: they break', 1.6, 4, 3, 5, 5, ' a set of four', 'drone'],
    ['Batteries', '4S LiPo, 650 mAh, XT30 plug. Three per drone gives a useful session', 78, 1, 12, 18, 3, ' each', 'drone'],
    ['Standoffs and screws', 'Four M2 × 20 mm standoffs, M2 screws in 6, 8, 10 and 12 mm, nylon lock nuts', 6, 1, 6, 10, 1, '', 'drone'],
    ['Wiring and strap', 'XT30 pigtail, silicone wire, heat-shrink, a 15 mm battery strap, grip pad', 10, 1, 5, 8, 1, '', 'drone'],
    ['Frame', 'The printed parts below (under 60 g of PA-CF or PETG, plus a little TPU), or the two plates cut in carbon fibre', 35, 1, 4, 40, 1, '', 'drone'],
    ['Radio transmitter', 'ExpressLRS 2.4 GHz handset that runs EdgeTX, one per pilot', 0, 1, 60, 120, 1, '', 'pilot'],
    ['LiPo charger', 'Balance charger for 1S–4S with a power supply; one can serve a group', 0, 1, 40, 75, 1, '', 'shared'],
    ['Soldering kit', 'Iron with a fine tip (60 W or more), lead-free solder, flux, helping hands', 0, 1, 30, 80, 1, '', 'shared'],
    ['Smoke stopper and meter', 'A smoke stopper or bench supply for the first power-up, and a multimeter', 0, 1, 15, 35, 1, '', 'shared'],
    ['Hand tools', 'Hex drivers (1.5, 2 mm), M2 nut driver, wire strippers, side cutters, zip ties', 0, 1, 15, 30, 1, '', 'shared'],
    ['Fire-safe battery bag', 'For charging and storing LiPos', 0, 1, 8, 15, 1, '', 'shared'],
]

STEPS = [
    ('Check the law where you will fly', 'Before you buy anything, read the rules for your country below, register if you have to, and find a legal place to practise: an open field away from people, roads and airports.'),
    ('Make the frame', 'Print the parts flat on the bed, no supports: bottom plate in PA-CF or PETG at 4 walls and 60% infill, the feet and guards in TPU. Or send the DXF of the two plates to a carbon-fibre cutting service: 3 mm for the bottom plate, 1.5–2 mm for the top. Never cut or sand carbon fibre yourself without wet cutting and a proper dust mask: the dust is harmful.'),
    ('Check the fit', 'Before soldering, bolt a motor to each arm with 6 mm screws (longer screws can touch the motor windings and short them), fit the standoffs and the top plate, and slide the camera plates into their slots. Ream any tight holes with a 2.2 mm drill.'),
    ('Mount the motors and stack', 'Bolt the motors on with wires pointing to the centre. Mount the AIO board on soft rubber grommets over the stack holes, arrow forwards. Leave room to reach the USB port.'),
    ('Solder', 'Shorten the motor wires to reach the pads, tin pads and wires, and solder them. Solder the XT30 lead to the battery pads, red to plus, with the capacitor that came with the board. Wire the receiver and the GPS to spare serial ports (UART) as the board\'s diagram shows, and the camera system to its plug or pads.'),
    ('Smoke test', 'With no propellers fitted, power up through a smoke stopper or a current-limited bench supply. If anything gets hot or the current climbs, unplug at once and look for a short. Only then plug in a battery directly.'),
    ('Fit the camera and GPS', 'Put the camera between the side plates, tilt it up about 10–20° and tighten the side screws. Stick the GPS module to the tray, sky side up, arrow forward, as far from the video transmitter as it will go, and zip-tie its wire.'),
    ('Close it up', 'Fit the top plate, the grip pad and the battery strap, route the receiver antenna away from the propellers, and fit the feet. Weigh it with a battery: it must stay under 250 g.'),
]

SETUP = [
    ('Flash INAV', 'Install the INAV Configurator on a computer, connect the board by USB, and flash the latest INAV release for your board. INAV is free and open source, and it does GPS position hold and return to home.'),
    ('Set up ports and receiver', 'In Ports, turn on Serial RX for the receiver\'s UART and GPS for the GPS UART. Bind the receiver to your radio with the same ExpressLRS binding phrase, and check every stick moves the right channel in the Receiver tab.'),
    ('Calibrate', 'Calibrate the accelerometer on a level surface in six positions, then the compass by turning the drone through every direction outdoors, away from metal. Wrong compass setup is the main cause of drones that circle away in position hold.'),
    ('Check the motors', 'Propellers off. In the Outputs tab, spin each motor and check its position and direction against the diagram for a quad X with props in. Swap direction in the ESC software if needed.'),
    ('Set the modes', 'Put ANGLE (self-levelling) on a switch as the normal mode, POSHOLD on a second position, and RTH (return to home) on its own switch. Set the return height above the trees and buildings where you fly, typically 30–50 m and never above 120 m.'),
    ('Set failsafe to return home', 'Set failsafe to RTH, then test it: hover a few metres up in an open field, switch off the radio, and watch it climb, come back and land. Arm only once the GPS shows a solid fix with eight or more satellites, so home is saved in the right place.'),
    ('Learn to fly', 'Spend some hours in a drone simulator with your radio first. Then hover low in ANGLE mode in an empty field, then practise POSHOLD and RTH. Keep it in sight the whole time.'),
]

USES = [
    ('Photos and video from above', 'Film a march, a picket or a community event from the side and above, from somewhere you are allowed to fly. Never fly over a crowd: it is illegal almost everywhere and dangerous, even with a small drone. A wide shot from the edge shows the size of an event better anyway.'),
    ('Counting a crowd', 'Police and press numbers for demonstrations are often disputed. A straight-down photo from the edge of a square, with a known area, lets you count people per square metre in sample patches and multiply: the standard method for crowd estimates.'),
    ('Mapping', 'Fly a grid at a fixed height with overlapping photos (INAV can fly waypoint missions), then turn them into a measured map or a 3D model with free photogrammetry software such as OpenDroneMap. Useful for community gardens, co-op farms, land disputes, flood damage.'),
    ('Housing and repairs', 'With the residents\' agreement, check roofs, gutters and walls a landlord says are fine, and keep dated photos for a tenants\' union case.'),
    ('Helping after disasters', 'After floods or storms, volunteer groups use small drones to look at damage and blocked roads. Work with the emergency services: their aircraft may be flying, and areas are often closed to drones.'),
]

# bigger cameras: each build is sized for one camera and carries that camera only
BIG = [
    ('TIA-5', 'An action camera, hard-mounted', 'An action camera of 120–160 g, screwed to a TPU mount angled 20–30° up. Stabilise the video afterwards in software (Gyroflow, free).',
     [('Frame', '5-inch, 220–230 mm wheelbase, 5 mm arms'), ('Motors', '2306 or 2207, 1700–1950 KV for 6S'), ('Propellers', '5-inch, three blades'),
      ('Battery', '6S LiPo, 1100–1300 mAh'), ('Electronics', 'The same INAV board, GPS and receiver as TIA-3, in 30 × 30 mm')],
     '700–800 g', '6–9 min, flown gently', 'Over 250 g: see the rules below'),
    ('TIA-7', 'An action camera on a small gimbal', 'The same action camera on a three-axis gimbal (about 200–250 g with the camera on top of it), for smooth, steady shots without software fixes.',
     [('Frame', '7-inch, 300–320 mm wheelbase, with a soft-mounted plate under the body for the gimbal'), ('Motors', '2806.5 or 2807, 1100–1300 KV for 6S'), ('Propellers', '7-inch, two blades'),
      ('Battery', '6S Li-ion pack of 21700 cells, 4000–4500 mAh: heavier than LiPo for its power but much longer in the air'), ('Electronics', 'As above, with a gimbal powered from a separate 5 V supply')],
     '1.2–1.4 kg', '15–20 min, cruising', 'Over 250 g: see the rules below'),
    ('TIA-10', 'A mirrorless camera on a full gimbal', 'A small mirrorless body with a light prime lens (500–700 g) on a three-axis gimbal (about 500 g): proper photographs and cinema-quality video.',
     [('Frame', '10-inch, 450–500 mm wheelbase, carbon arms, with landing legs tall enough to clear the gimbal'), ('Motors', '3110 or 3115, 800–950 KV for 6S'), ('Propellers', '10-inch, two blades, carbon'),
      ('Battery', '6S LiPo, 5000–6000 mAh'), ('Electronics', 'As above; add a second GPS or a rangefinder for steadier hovering, and a 5 V/12 V supply for the gimbal')],
     '3.2–3.6 kg', '10–13 min', 'Over 250 g and over 2 kg: see the rules below'),
]

LAW = [
    ('China', 'Every drone must be registered under its owner\'s real name, whatever it weighs, with fines for flying unregistered. Drones under 250 g may fly below 50 m and light drones below 120 m, in permitted airspace only. In Beijing, since 1 May 2026, drones and their key parts may not be sold, brought into the city or stored freely: no more than three drones or ten core components at one place inside the Sixth Ring Road. Building drones in Beijing is, in practice, not allowed.', 'https://uas.caac.gov.cn/', 'CAAC drone registration'),
    ('United Kingdom', 'Under 250 g you may fly over uninvolved people, but never over crowds. You need a Flyer ID (free test) for any drone of 100 g or more, and an Operator ID if it weighs 100 g or more and has a camera. Max 120 m, in direct sight; flying by goggles (FPV) needs an observer beside you. Never in an airport\'s flight restriction zone.', 'https://www.caa.co.uk/drones/open-category/drone-code/getting-what-you-need-to-fly-legally/', 'UK Civil Aviation Authority'),
    ('European Union', 'A privately built drone under 250 g flies in subcategory A1: no training required, but you must register as an operator if it has a camera. You may fly over uninvolved people but should avoid it, and never over assemblies of people. Max 120 m.', 'https://www.easa.europa.eu/en/node/119320', 'EASA'),
    ('United States', 'Recreational flyers must pass the free TRUST test and carry proof. Under 250 g (0.55 lb) you need not register, and so need no Remote ID. Fly at or below 400 ft in uncontrolled airspace, in sight or with an observer next to you; controlled airspace needs authorisation through LAANC.', 'https://faa.gov/uas/recreational_flyers', 'FAA'),
    ('India', 'Nano drones (250 g or less) need no remote pilot certificate and no type certificate. No permission is needed in green zones, up to 400 ft (120 m); yellow and red zones need permission. Check the zone on the Digital Sky airspace map before every flight, and check whether your drone must be registered there.', 'https://www.pib.gov.in/PressReleseDetailm.aspx?PRID=1749154', 'Ministry of Civil Aviation'),
]

DRONE_CSS = """
.dr-big { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 12px; margin: 0 0 18px; }
.dr-big article { border: 1px solid #262626; border-top: 3px solid #7FE3FF; background: #0B0B0C; padding: 16px 18px; }
.dr-big .dr-bk { margin: 0; font: 12px var(--mono); letter-spacing: 0.14em; color: #7FE3FF; }
.dr-big h3 { margin: 4px 0 8px; font: 600 20px/1.25 var(--serif); color: #FFFFFF; }
.dr-big article > p:not(.dr-bk) { margin: 0 0 10px; font: 15px/1.5 var(--serif); color: #CFC6BD; }
.dr-big dl { margin: 0; display: grid; grid-template-columns: 112px 1fr; gap: 6px 10px; font: 13px/1.45 var(--mono); }
.dr-big dt { color: #8A807A; } .dr-big dd { margin: 0; color: #EDE6DC; }
.dr { display: grid; grid-template-columns: 1fr 360px; border: 1px solid #262626; background: #070708; }
@media (max-width: 920px) { .dr { grid-template-columns: 1fr; } }
.dr-stage { position: relative; height: min(70vh, 620px); min-height: 360px; touch-action: none; }
.dr-stage canvas { display: block; width: 100%; height: 100%; cursor: grab; }
#dr-load { position: absolute; inset: 0; display: grid; place-items: center; font: 13px var(--mono); color: #A89C95; }
#dr-load[hidden] { display: none; }
#dr-solo { position: absolute; top: 10px; left: 10px; }
#dr-solo[hidden] { display: none; }
.dr-ctl { position: absolute; left: 12px; bottom: 10px; right: 12px; display: flex; flex-wrap: wrap; gap: 6px 16px; align-items: center; font: 12px var(--mono); color: #CFC6BD; }
.dr-ctl input[type=checkbox], .dr-ctl input[type=range] { accent-color: #FF2A2A; vertical-align: -2px; }
.dr-side { border-left: 1px solid #262626; padding: 14px; max-height: min(70vh, 620px); overflow-y: auto; }
@media (max-width: 920px) { .dr-side { border-left: 0; border-top: 1px solid #262626; max-height: none; } }
#dr-parts { list-style: none; margin: 0; padding: 0; }
#dr-parts li { padding: 10px 0; border-bottom: 1px solid #1A1A1A; }
.dr-pn { display: block; width: 100%; text-align: left; padding: 0; border: 0; background: none; color: #EDE6DC; cursor: pointer; }
.dr-pn b { display: block; font: 600 15px var(--serif); } .dr-pn b i { font-style: normal; color: #FF2A2A; font-family: var(--mono); font-size: 12px; }
.dr-pn[aria-pressed=true] b { color: #F2C14E; }
.dr-pn small, .dr-mat { display: block; font: 12px var(--mono); color: #8A7B75; }
.dr-mat { margin-top: 3px; font-family: var(--serif); font-size: 13px; }
.dr-fl { display: flex; gap: 12px; margin-top: 4px; font: 12px var(--mono); } .dr-fl a { color: #FF2A2A; }
.dr-zip { display: block; margin-top: 12px; }
.dr-tbl { width: 100%; border-collapse: collapse; font-size: 15px; }
.dr-tbl th, .dr-tbl td { padding: 8px 10px; border-bottom: 1px solid #1F1F1F; text-align: left; vertical-align: top; color: #D9D2C9; font-family: var(--serif); }
.dr-tbl thead th { font: 11px var(--mono); text-transform: uppercase; letter-spacing: .06em; color: #8A7B75; }
.dr-tbl td.n { font-family: var(--mono); font-size: 13px; white-space: nowrap; text-align: right; }
.dr-tbl td:first-child { color: #FFFFFF; white-space: nowrap; }
.dr-tbl input { width: 64px; padding: 4px 6px; background: #000; color: #FFF; border: 1px solid #333; font: 13px var(--mono); text-align: right; }
.dr-tw { overflow-x: auto; }
.dr-sub { margin: 26px 0 10px; font: 12px var(--mono); letter-spacing: .08em; text-transform: uppercase; color: #A89C95; }
.dr-wbar { position: relative; height: 22px; margin: 14px 0 6px; background: #141414; border: 1px solid #262626; }
.dr-wbar i { position: absolute; left: 0; top: 0; bottom: 0; background: #34CFB0; transition: width .2s; }
.dr-wbar.over i { background: #FF2A2A; }
.dr-wbar b { position: absolute; right: 0; top: -18px; font: 11px var(--mono); color: #8A7B75; font-weight: 400; }
#dr-wout, #dr-gout { font: 17px/1.5 var(--serif); color: #EDE6DC; } #dr-wout b, #dr-gout b { color: #FFFFFF; }
.dr-g { display: flex; flex-wrap: wrap; gap: 14px 24px; margin: 8px 0 14px; font: 13px var(--mono); color: #CFC6BD; }
.dr-g input { width: 70px; margin-left: 8px; padding: 6px; background: #000; color: #FFF; border: 1px solid #333; font: 14px var(--mono); }
.dr-steps { counter-reset: s; list-style: none; margin: 0; padding: 0; max-width: 46em; }
.dr-steps li { counter-increment: s; position: relative; padding: 0 0 18px 46px; }
.dr-steps li::before { content: counter(s, decimal-leading-zero); position: absolute; left: 0; top: 2px; font: 14px var(--mono); color: #FF2A2A; }
.dr-steps b { display: block; margin-bottom: 3px; font: 600 18px var(--serif); color: #FFFFFF; }
.dr-steps p { margin: 0; font: 17px/1.55 var(--serif); color: #D9D2C9; }
.dr-law { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px; }
.dr-law div { padding: 16px; border: 1px solid #262626; background: #0A0A0A; }
.dr-law h3 { margin: 0 0 6px; font: 600 18px var(--serif); color: #FFFFFF; }
.dr-law p { margin: 0 0 8px; font: 15px/1.5 var(--serif); color: #D9D2C9; }
.dr-law a { font: 12px var(--mono); color: #FF2A2A; }
.dr-warn { max-width: 46em; padding: 14px 16px; border-left: 3px solid #F2C14E; background: #0E0C06; font: 16px/1.55 var(--serif); color: #E8DFC9; }
.dr-warn b { color: #F2C14E; }
"""


def build_drone(page, dm, sec_head, esc, attr, ABOUT_CSS, _v):
    meta = json.loads((ROOT / 'assets' / 'drone' / 'parts.json').read_text())
    # one download with everything
    z = ROOT / 'assets' / 'drone' / 'tia-3-parts.zip'
    def add(zf, name, data):   # fixed dates, so the zip only changes when its contents do
        zi = zipfile.ZipInfo(name, date_time=(2026, 12, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED; zf.writestr(zi, data)
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for p in meta['parts']:
            for ext in (['stl', 'svg', 'dxf'] if p['cut'] else ['stl']):
                add(zf, f"tia-3/{p['key']}.{ext}", (ROOT / 'assets' / 'drone' / f"{p['key']}.{ext}").read_bytes())
        add(zf, 'tia-3/README.txt', 'TIA-3: a 3.5-inch camera quadcopter under 250 g\nTechnical Invariance Authority, https://invariancetech.info/experiments/drone/\n\n' +
                    '\n'.join(f"{p['name']} x{p['count']}: {p['mat']}. {p['desc']}" for p in meta['parts']) +
                    '\n\nPrint flat, no supports. STL and DXF are in millimetres. The DXF and SVG are 1:1 cutting outlines for carbon fibre.\n' +
                    'Not yet flight-tested by us: check the fit with your own parts before you build.\nLicence: CC BY-SA 4.0.\n')
    ztotal = round(z.stat().st_size / 1024)
    grams_frame = round(sum(p['grams'] * p['count'] for p in meta['parts'] if p['key'] != 'prop-guard'), 1)
    BOM[9][2] = grams_frame
    lo = sum(b[4] * b[6] for b in BOM if b[8] == 'drone'); hi = sum(b[5] * b[6] for b in BOM if b[8] == 'drone')
    lo, hi = int(round(lo, -1)), int(round(hi, -1))
    def buy(b):
        n = b[6]
        if b[0] == 'Propellers': return '5 sets'
        return f'{n}' if n > 1 else '1'
    bom_rows = ''.join(
        f'<tr><td>{esc(b[0])}</td><td>{esc(b[1])}</td><td class="n">{buy(b)}</td>'
        f'<td class="n">{("<input type=number min=0 step=0.5 value=" + str(b[2]) + " data-w=" + str(b[3]) + " aria-label=\"" + attr(b[0]) + " grams each\">" + (" × " + str(b[3]) if b[3] > 1 else "")) if b[8] == "drone" else "—"}</td>'
        f'<td class="n">${b[4]}–{b[5]}{esc(b[7])}</td></tr>'
        for b in BOM)
    law = ''.join(f'<div><h3>{esc(c)}</h3><p>{esc(t)}</p><a href="{u}">{esc(s)} →</a></div>' for c, t, u, s in LAW)
    big = ''.join(f'<article><p class="dr-bk">{esc(c)}</p><h3>{esc(t)}</h3><p>{esc(cam)}</p><dl>' + ''.join(f'<dt>{esc(a)}</dt><dd>{esc(b)}</dd>' for a, b in parts) +
                  f'<dt>Weight, flying</dt><dd>{esc(w)}</dd><dt>In the air</dt><dd>{esc(ft)}</dd><dt>Law</dt><dd>{esc(lw)}</dd></dl></article>' for c, t, cam, parts, w, ft, lw in BIG)
    steps = lambda L: '<ol class="dr-steps">' + ''.join(f'<li><b>{esc(a)}</b><p>{esc(b)}</p></li>' for a, b in L) + '</ol>'
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick" style="color: #B48CFF">{dm('#B48CFF')}Lab · Build{dm('#B48CFF')}</p>
    <h1 class="dk-h1">Build a drone</h1>
    <p class="dk-lede">TIA-3 is a small camera drone you can build yourself: under 250 g, with GPS, position hold, return to home and HD recording. Everything it's made of is either bought off the shelf or printed flat from the files on this page. It costs roughly ${lo}–{hi} in parts per drone, about what a cheap ready-made camera drone costs. The difference is that you can repair or replace every piece of it, and nothing is locked to a company's app or account.</p>
  </section>
  <section class="dk-sec ab-wrap">
    {sec_head('I', 'The design', 'Drag to turn it, scroll or pinch to zoom. Pick a part to see it on its own and download it.', '#B48CFF')}
    <div class="dr">
      <div class="dr-stage"><canvas id="dr-cv" aria-label="3D model of the TIA-3 drone"></canvas><div id="dr-load">Loading the model…</div>
        <button type="button" class="dk-btn alt" id="dr-solo" hidden>← Whole drone</button>
        <div class="dr-ctl"><label><input type="checkbox" id="dr-bought" checked> Bought parts</label><label><input type="checkbox" id="dr-feet" checked> Feet</label><label><input type="checkbox" id="dr-guards"> Propeller guards</label><label>Pull apart <input type="range" id="dr-ex" min="0" max="1" step="0.01" value="0"></label></div>
      </div>
      <div class="dr-side"><ul id="dr-parts"></ul><a class="dk-btn dr-zip" href="/assets/drone/tia-3-parts.zip" download>Download every file ({ztotal} KB)</a></div>
    </div>
    <div class="ab-prose">
      <p>Every printed part is flat, so it prints with no supports on any printer, and the two plates can be cut from carbon fibre using the same outlines (the SVG and DXF files). Wheelbase {meta['wheelbase']:.0f} mm, for 3.5-inch propellers; the design leaves at least {meta['clearance_mm']} mm between the propeller tips and anything in their way. The printed frame weighs about {grams_frame} g.</p>
      <p class="dr-warn"><b>Not yet flight-tested by us.</b> The files are checked to be solid and correctly sized, and the clearances are worked out, but nobody has flown this exact frame yet. Print one first, check every part fits your motors and boards, and fly it gently in an open field before you trust it. Tell us how it goes.</p>
    </div>
  </section>
  <section class="dk-sec ab-wrap">
    {sec_head('II', 'What to buy', 'Prices are rough, in US dollars, late 2026: check before you order. Change the weights to match your parts.', RED)}
    <div class="dr-tw"><table class="dr-tbl"><thead><tr><th>Part</th><th>What to look for</th><th>Buy</th><th>Grams each, flying</th><th>Price</th></tr></thead><tbody>{bom_rows}</tbody></table></div>
    <p class="dr-sub">Weight check</p>
    <div class="dr-wbar" id="dr-wbar"><i></i><b>250 g</b></div>
    <p id="dr-wout" aria-live="polite"></p>
  </section>
  <section class="dk-sec ab-wrap">
    {sec_head('III', 'Build them together', 'Buying for a group cuts the cost: one set of tools and one charger serves everyone.', '#F2C14E')}
    <div class="dr-g"><label>Drones <input type="number" id="dr-nd" min="1" max="200" value="5"></label><label>Pilots <input type="number" id="dr-np" min="1" max="200" value="5"></label><label>Spare-parts share <input type="number" id="dr-sp" min="0" max="100" value="15">%</label></div>
    <p id="dr-gout" aria-live="polite"></p>
    <div class="ab-prose">
      <p><b>How to run a group build.</b> One person checks the law and finds a practice field. One orders everything from as few shops as possible, so it arrives together; allow two to four weeks for shipping. One person who has soldered before runs the build days. Hold two sessions: one to print or cut the frames and fit the parts, one to solder and set up. Keep a shared box of spares (propellers, a motor or two, screws, a spare printed bottom plate) and a log of who has which batteries, because LiPos need care.</p>
      <p>Pool the tools: a group needs one good soldering iron, one smoke stopper, one charger and a fire-safe bag, not one each. A makerspace or library with a 3D printer can print every frame for the cost of the plastic.</p>
    </div>
  </section>
  <section class="dk-sec ab-wrap">
    {sec_head('IV', 'Put it together', 'About an afternoon for someone who has soldered before.', '#34CFB0')}
    {steps(STEPS)}
  </section>
  <section class="dk-sec ab-wrap">
    {sec_head('V', 'Set it up and learn to fly', 'With INAV, free open-source flight software that does GPS position hold and return to home.', '#4DA3FF')}
    {steps(SETUP)}
    <p class="dr-warn"><b>Before every flight:</b> propellers tight and undamaged, battery strapped, GPS fix with eight or more satellites, return-to-home tested at this field, and nobody standing under where you will fly. LiPo batteries can catch fire if damaged or overcharged: charge them in a fire-safe bag, never unattended, and store them at storage charge.</p>
  </section>
  <section class="dk-sec ab-wrap">
    {sec_head('VI', 'Fly it legally', 'The main rules for a drone under 250 g with a camera. Rules change: check the official page before you fly.', '#FF6B3D')}
    <div class="dr-law">{law}</div>
    <div class="ab-prose"><p>Everywhere: stay at or below 120 m (400 ft), keep it in sight, keep away from airports, emergency scenes and other aircraft, never fly over crowds, and respect people's privacy. Don't film into homes or gardens.</p></div>
  </section>
  <section class="dk-sec ab-wrap">
    {sec_head('VII', 'What to use it for', 'Small drones are a cheap way to see and record from above.', '#FF4FA3')}
    {steps(USES)}
    <p class="dr-warn"><b>Protect the people you film.</b> Faces in a photo of a demonstration can be used against the people in it. Blur faces before you post, ask before filming people up close, and keep the original files safe.</p>
  </section>
  <section class="dk-sec ab-wrap">
    {sec_head('VIII', 'Bigger cameras', 'Three larger builds, each sized for one kind of camera and nothing else. All are heavier than 250 g, so the rules are stricter.', '#7FE3FF')}
    <div class="dr-big">{big}</div>
    <div class="ab-prose">
      <p><b>Sizing for the camera.</b> A multirotor needs about twice its weight in thrust to fly safely, so every gram of camera costs motors, propellers and battery. Start from the camera you own, weigh it with its mount or gimbal, and pick the smallest build that carries it. Weights and flight times here are estimates for typical parts.</p>
      <p><b>A camera, and only a camera.</b> Each frame has a fixed mount for its camera or gimbal and nothing else: no hooks, no release, no cargo bay. That is all these drones are for.</p>
      <p><b>Above 250 g the rules change.</b> In the EU and UK a home-built drone over 250 g flies in the A3 subcategory: far from people and at least 150 m from homes, shops, factories and parks, with operator registration and the online test. In the US it must be registered with the FAA and broadcast Remote ID. In India a drone over 250 g needs a registration number on Digital Sky. In China it must be registered under your real name, and in Beijing you should not build one at all (see section VI).</p>
      <p class="dr-warn"><b>Not yet flight-tested by us.</b> These are part specifications from standard builds of each size, not tested designs. Heavier drones hurt people when they fall: test over empty ground, keep well away from everyone, and never fly over a crowd.</p>
    </div>
  </section>
</div>"""
    (ROOT / 'assets' / 'drone' / 'cost.json').write_text(json.dumps({'lo': lo, 'hi': hi}))
    out = page('Build a drone · TIA Lab', 'TIA-3: build a small GPS camera drone under 250 g from bought parts and flat-printed or carbon-cut plates. Free 3D files, parts list, group-build planner, setup and the law.',
               '/experiments/drone/', body, css=ABOUT_CSS + DRONE_CSS, script=False, active=None,
               scripts=f'<script>window.DR_BOM={json.dumps([[b[0], b[4], b[5], b[6], b[8]] for b in BOM])};</script>\n<script src="/assets/drone.js?v={_v("assets/drone.js")}" defer></script>\n<script src="/assets/drone-plan.js?v={_v("assets/drone-plan.js")}" defer></script>\n')
    d = ROOT / 'experiments' / 'drone'
    d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')
