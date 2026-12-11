"""Futures: megaprojects for a planned humanity, each a live simulation (assets/futures.js) with its figures and a short
account of what it would take. Writes futures/index.html and futures/<slug>/index.html.
Run from build_archive.py after the other pages, or alone:  python3 tools/build_futures.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

KEYS = {'oneill': ['Size, spin and the gravity read-outs exact for the radius chosen', 'Spin at its true rate times the Time setting', 'Mirrors open and close once a simulated day, much sped up', 'Land, towns and clouds modelled, not mapped'], 'elevator': ['Earth, station and counterweight heights to scale; the tether drawn far thicker than it is', 'Taper from the rotating-frame potential, safety factor 2', 'The climber: one second is six hours; the Earth’s turning slowed', 'Release fates are exact two-body orbits'], 'tokamak': ['Dimensions after ITER: R = 6.2 m, a = 2.0 m, κ = 1.7', 'Fusion rate: Bosch and Hale (1992); flat profiles, Zeff = 1.7', 'A 0-D estimate: ITER’s own design point is Q = 10', 'Field-line pitch illustrative, q from about 1 to 3'], 'grid': ['Demand: Ember, 2024; the four smallest regions share the remaining 28% equally', 'Sun position exact for an equinox; solar output follows the Sun’s height', 'Wind varies slowly round its average; firm power covers what the shares leave', 'HVDC: 3.5% per 1,000 km plus 1.5% at the converters'], 'dyson': ["The Sun to size; the swarm's distances compressed unless True distances is on", "Periods follow Kepler's third law, T² = a³", 'Collectors face the Sun: bright from its side, black from behind', 'Each point stands for many square kilometres of film'], 'belt': ['Orbits and periods to scale', 'The Sun and planets drawn about 1,000× too big', "Freighters fly true Hohmann ellipses, placed by Kepler's equation", "The gaps sit at Jupiter's 3:1, 5:2 and 7:3 resonances"], 'mars': ['Axial tilt 25.19°, day 24 h 37 min', 'Terrain modelled, not mapped: the named features are at their true coordinates', 'Relief not to vertical scale', 'The thousand years are one possible schedule, not a forecast'], 'earth': ['Real coastlines; axial tilt 23.44°', 'The shade drawn at 4 Earth radii (really 235) and its dimming shown 6× stronger', 'Warming is the equilibrium response, about 3 °C per doubling of CO₂', 'Ice and desert changes are illustrative'], 'europa': ['Tidally locked: the same face always towards Jupiter', 'Jupiter at its true apparent size, about 12° across', "Day and night follow the 3.55-day orbit, with an eclipse in Jupiter's shadow each time round", 'Cracks and chaos modelled; Conamara, Pwyll and Thera at their true places'], 'warp': ['Bubble shape after Alcubierre (1994); blue marks contraction, red expansion', 'What a passenger would really see is an open research question', 'Journey times are exact for the speed chosen; the drive itself is hypothetical']}

PROJECTS = [
    {
        'slug': 'dyson-swarm', 'fx': 'dyson', 'title': 'The Dyson swarm', 'kick': 'Energy',
        'lede': 'A cloud of mirrors and collectors on their own orbits round the Sun, closing in year by year until they catch a real share of its light. Not a solid shell, which no material could hold, but a swarm.',
        'cap': 'The Sun, and a swarm of collectors on seven shells and twenty-four planes of orbit. Collectors face the Sun: from its side they shine, from behind they are black against it. Drag to turn, scroll on the picture to come closer.',
        'facts': [('The Sun’s output', '3.83 × 10²⁶ W'), ('Humanity uses', 'about 20 TW'), ('Ratio', 'about 20 trillion to one'), ('Material', 'Mercury, at about 1 kg/m²')],
        'body': [
            ('What it is', 'The Sun puts out 3.83 × 10²⁶ watts. Everything humanity uses, all its fuel and electricity together, comes to roughly 20 terawatts, about one twenty-trillionth of that. A swarm of thin collectors in orbit could catch a growing share of it, and send the power on by laser or microwave, or use it where it is caught: for industry in space, for driving ships, for computing.'),
            ('What it would take', 'Panels at a kilogram per square metre, enough to wrap a sphere at Earth’s distance from the Sun, weigh about as much as the planet Mercury. So the usual plan begins by taking Mercury apart: mines and factories on its surface, powered by the collectors they have already launched, each generation building the next. The work grows on itself, which is why it could take decades rather than millennia once it starts.'),
            ('Why it needs a plan', 'No firm builds something whose first return comes after its owners are dead, and no market prices the light of a star. A project like this only makes sense for a humanity that decides, together, what it wants to have in a hundred years, and works back from there.'),
        ],
    },
    {
        'slug': 'asteroid-mining', 'fx': 'belt', 'title': 'Mining the asteroids', 'kick': 'Materials',
        'lede': 'Between Mars and Jupiter turn more than a million rocks bigger than a kilometre, some of them nearly pure metal. Brought in by freighter, their iron, nickel and platinum could take the mining off the Earth.',
        'cap': 'The inner Solar System: Earth, Mars and Jupiter on their true orbits and at their true speeds, the belt with the gaps Jupiter has cleared in it, and freighters (red) carrying metal in to Earth’s orbit. Drag to turn.',
        'facts': [('Mass of the belt', 'about 2.4 × 10²¹ kg'), ('Psyche', 'about 2.3 × 10¹⁹ kg'), ('World steel', 'about 1.9 billion t a year'), ('Belt’s distance', '2.1 to 3.3 AU')],
        'body': [
            ('What it is', 'The belt holds about 2.4 × 10²¹ kilograms of rock and metal, a few per cent of the Moon. One asteroid alone, 16 Psyche, about 220 kilometres across, is thought to be largely iron and nickel: some 2.3 × 10±⁹ kilograms. The world makes about 1.9 billion tonnes of steel a year. Psyche on its own could supply that for longer than there have been people.'),
            ('What it would take', 'Robotic mining stations on the rocks, refining in place with sunlight, and slow freighters running between the belt and high orbit round the Earth, where the metal is worked into the structures for everything else on these pages: the collectors, the habitats, the shade. Little of it needs to come down to the ground at all.'),
            ('Why it needs a plan', 'Under capital a sky full of platinum is a threat to the price of platinum, and the first owners would sit on it. Planned, it is the end of open-pit mines, of tailings dams and of children in cobalt pits: the heavy industry leaves the planet it has been wrecking.'),
        ],
    },
    {
        'slug': 'terraforming-mars', 'fx': 'mars', 'title': 'Terraforming Mars', 'kick': 'Worlds',
        'lede': 'Mars has the ground of a world and almost none of the air. Over centuries it could be given an atmosphere thick enough to hold heat and water, a sea in its northern lowlands, and the first living green on another planet.',
        'cap': 'Mars over a thousand years of work: the air thickening from butterscotch haze to blue, the poles shrinking, a sea filling the northern lowlands, plants spreading, and on the night side the lights of its towns. Move the slider through the centuries; drag to turn.',
        'facts': [('Air today', '0.6 kPa, under 1% of Earth’s'), ('Mean temperature', 'about −63 °C'), ('Gravity', '0.38 g'), ('Day', '24 h 37 min')],
        'body': [
            ('What it is', 'Mars today has a surface pressure of about 0.6 kilopascals, under one per cent of the Earth’s, and a mean temperature near −63 °C. Water is there, frozen in the poles and the ground. The northern hemisphere is mostly a low plain, where a sea would gather if the water could stay liquid.'),
            ('What it would take', 'Melting the polar carbon dioxide would not be enough on its own: studies of what is there suggest it would give only a small fraction of Earth’s pressure. Air would have to be made and brought: greenhouse gases manufactured on the planet, volatile ice steered in from the outer system, mirrors in orbit to warm the poles. It is the work of centuries, and the slider here is a picture of one way it could go, not a forecast. Long before the air is breathable, people would live in pressurised towns, which is what the lights are.'),
            ('Why it needs a plan', 'Nobody alive at the start would see the end. A terraformed Mars is something one generation builds for others it will never meet, which is the opposite of how capital counts.'),
        ],
    },
    {
        'slug': 'repairing-the-earth', 'fx': 'earth', 'title': 'Repairing the Earth', 'kick': 'Climate',
        'lede': 'The first megaproject is this one: draw the carbon back out of the air, shade the planet while that happens, and give the ice back to the poles.',
        'cap': 'The Earth over a hundred years of repair. As carbon dioxide falls, the deserts give ground back and the ice returns towards the poles. The shade, a cloud of thin films far sunward at L1, appears as its slider rises (drawn much closer than its real 1.5 million km, and its dimming shown six times stronger, so both can be seen). Drag to turn.',
        'facts': [('CO₂ now', 'about 427 ppm'), ('Before industry', 'about 280 ppm'), ('1 ppm of CO₂', 'about 7.8 billion t'), ('L1', '1.5 million km sunward')],
        'body': [
            ('What it is', 'Carbon dioxide in the air was about 280 parts per million before industry and is about 427 now. Each part per million is about 7.8 billion tonnes of it. Bringing it back to 300 means taking out close to a trillion tonnes: by forests, by soil, by rock that weathers and binds it, and by machines that pull it from the air and bury it.'),
            ('A shade while it happens', 'Drawing carbon down takes decades; the heat is here now. A cloud of thin films at the Lagrange point L1, a million and a half kilometres towards the Sun, could cut the sunlight reaching Earth by a percent or two, enough to offset much of the warming, and be steered away again once the carbon is down. The read-outs use the standard simple model: forcing of 5.35 times the logarithm of the CO₂ ratio, against about three degrees of eventual warming for each doubling.'),
            ('Why it needs a plan', 'The carbon was put there for profit, and no one profits from taking it back. Only a humanity that owns its industry together can decide to spend it on repairing the planet instead of on whatever sells.'),
        ],
    },
    {
        'slug': 'europa', 'fx': 'europa', 'title': 'A town under Europa', 'kick': 'Worlds',
        'lede': 'Under twenty-odd kilometres of ice, Jupiter’s moon Europa hides an ocean with about twice the water of all the Earth’s seas. The ice that hides it is also the shield that would make it possible to live there.',
        'cap': 'Europa, with Jupiter behind it: its long cracks and its broken chaos terrain, and the shafts of a town glowing through the ice. Beside it, a section through the shell; move the town down towards the ocean and watch what the ice keeps out.',
        'facts': [('Ice shell', 'about 15 to 25 km'), ('Ocean', 'about 100 km deep'), ('Surface', 'about −160 °C'), ('Gravity', '0.13 g')],
        'body': [
            ('What it is', 'Europa is a little smaller than our Moon. Its ice shell is thought to be about 15 to 25 kilometres thick, over an ocean perhaps 100 kilometres deep: about twice the water of every ocean on Earth, kept liquid by Jupiter’s tides. The surface is around −160 °C and bathed in Jupiter’s radiation, about 5.4 sieverts a day, a deadly dose in hours.'),
            ('What it would take', 'The ice is the answer to the radiation. A few metres of it block the worst; a town built inside the shell, reached by shafts and lit and warmed by reactors, would be safe from it. Deeper, near the ocean, it would sit beside the likeliest place in the Solar System to find life of a second, separate origin, and could study it without contaminating it.'),
            ('Why it needs a plan', 'There is nothing on Europa to sell. What there is to gain is knowledge, and the chance of finding out whether life began twice: the kind of return only a society that values understanding for its own sake would ever pay for.'),
        ],
    },
    {
        'slug': 'warp-drive', 'fx': 'warp', 'title': 'Faster than light', 'kick': 'Beyond',
        'lede': 'Nothing can pass light in space, but space itself can move as it likes. A warp drive would ride a bubble of it: squeezed in front, stretched behind, the ship inside sitting still while the bubble carries it to the stars.',
        'cap': 'A ship in its warp bubble. Below light speed the bubble rests; past it, space crowds forward through the bubble wall, the stars ahead shift blue and stream into a tunnel, those behind fall red. Move the speed and watch the journey times; drag to turn.',
        'facts': [('Proxima Centauri', '4.24 light years'), ('The galaxy\u2019s centre', 'about 26,000 light years'), ('Andromeda', 'about 2.5 million light years'), ('Status', 'allowed on paper, never built')],
        'body': [
            ('What it is', 'In 1994 the physicist Miguel Alcubierre showed that Einstein\u2019s equations allow a region of space to move faster than light: contract the space in front of a ship, expand it behind, and the ship rides along in a flat bubble, feeling no acceleration and breaking no local speed limit. Light speed is a limit on things moving through space, not on space itself, which is how distant galaxies already recede from us faster than light.'),
            ('What it would take', 'Something no one knows how to make: negative energy, in quantities that early estimates put beyond the mass of the observable universe. Later reworkings of the bubble\u2019s shape brought the figure down by many orders of magnitude, and a few recent papers look for versions without negative energy at all, but none is close to a design. There are other problems too: steering a bubble you cannot signal through, and what such a drive would do to cause and effect. This page is the furthest out of all of them: a picture of what physics has not ruled out.'),
            ('Why it belongs here', 'Even the research is the kind capital does not fund: decades of theory with no product at the end. And if it ever worked, the first question would be who gets to go. A humanity that has already learned to plan together at the scale of a star system is the only kind that should be trusted with the galaxy.'),
        ],
    },
    {
        'slug': 'oneill-cylinder', 'fx': 'oneill', 'title': 'The O’Neill cylinder', 'kick': 'Habitat',
        'lede': 'A town turned inside out: land on the inside of a spinning cylinder kilometres long, the spin standing in for gravity, sunlight let in through long windows by mirrors that open each morning.',
        'cap': 'Island Three, 8 km across and 32 km long, with its twin turning the other way. Three strips of land alternate with three of window; the mirrors hinged at the far end throw sunlight in, and open and close to make the day. Part of the near side is cut away so you can see in. Spin is at its true rate times the Time setting; change the radius and gravity and watch what the people inside would feel.',
        'facts': [('Size', '8 km by 32 km'), ('Spin for 1 g', 'once every 127 s'), ('Land inside', 'about 400 km²'), ('Built from', 'lunar and asteroid rock')],
        'body': [
            ('What it is', 'In 1974 the physicist Gerard O’Neill worked out, with his students at Princeton, that the best place for people in space is not a planet’s surface but a structure built from its rock. A cylinder spinning about its long axis gives everyone inside a floor and a weight, because the floor keeps pushing them round. At 4 kilometres radius it needs to turn only once every two minutes for full Earth gravity, slow enough that nobody would feel the turning. The land is the inside of the hull; the sky is the land across the way, 8 kilometres overhead, seen through blue air.'),
            ('How it works', 'Gravity inside is ω²r: full at the floor, falling to nothing at the axis, where ships dock and industry can work weightless. The rock and soil behind the land, several tonnes over every square metre, shield the people from cosmic rays. Sunlight never shines in directly: the axis points at the Sun, and long mirrors turn the light in through the windows. Swing the mirrors and you set the length of the day and the seasons. Two cylinders turning opposite ways cancel each other’s gyroscopic stiffness, so the pair can be turned once an orbit to keep facing the Sun.'),
            ('Why it needs a plan', 'Nothing about it is beyond engineering; all of it is beyond accounting. The first one would take decades of mining on the Moon and the asteroids before anyone could live in it, and it would never pay a return a shareholder could wait for. It is housing for millions, built as a public work by people who mean to live there.'),
        ],
    },
    {
        'slug': 'space-elevator', 'fx': 'elevator', 'title': 'The space elevator', 'kick': 'Transport',
        'lede': 'A ribbon from the equator to beyond geostationary orbit, held taut by the Earth’s own turning. Climbers ride it up on electricity instead of burning their weight in fuel.',
        'cap': 'The Earth, and a tether from an ocean platform on the equator out to a counterweight 100,000 km up, with a station at geostationary height and a climber on its way. Choose the tether’s material and see the taper it would need; the climber’s read-outs show the weight it feels and where it would go if it let go. One second here is six hours of climbing; the Earth’s turning is slowed.',
        'facts': [('Station', '35,786 km up'), ('Counterweight', 'about 100,000 km up'), ('Energy to orbit', 'about 13 kWh per kg'), ('Missing', 'a strong enough material')],
        'body': [
            ('What it is', 'Every rocket burns most of its mass to lift a little. A space elevator replaces the rocket with a rope. Stretch a tether from the equator past geostationary orbit, the height where an orbit takes exactly a day, and put a weight on the far end. Below that height gravity pulls the tether down; above it, the Earth’s turning flings it outward. Balanced, it hangs taut both ways from the station, in tension everywhere and compression nowhere, and climbers can ride it up on electric power.'),
            ('What stops it', 'The tether must hold its own weight down through the gravity well. The arithmetic fixes how fast it has to thicken towards the station, and it depends only on the material’s strength against its density. For steel the widening is a number with sixty-seven digits, for the best fibres made today about twelve: impossible. Carbon nanotubes and graphene would need a taper of only five to seven times, but nobody can yet make them kilometres long without flaws. The idea waits on one material.'),
            ('Why it needs a plan', 'If the material arrives, the elevator would cut the cost of reaching orbit from fuel to electricity, about 13 kilowatt-hours per kilogram. Built privately, that cheapness would become a toll on a single gate to space, owned by whoever got there first. It is the clearest case on these pages of infrastructure that has to belong to everyone or will be used against them.'),
        ],
    },
    {
        'slug': 'fusion', 'fx': 'tokamak', 'title': 'Fusion power', 'kick': 'Energy',
        'lede': 'A star’s furnace held in a magnetic bottle: hydrogen heated to ten times the temperature of the Sun’s core until its nuclei fuse and give off the energy that lights the stars.',
        'cap': 'A tokamak at the size of ITER, cut away: the plasma glowing in its D-shaped chamber, the field lines winding round it, the coils that make the field. The read-outs come from a simple power balance with real fusion rates: change the temperature, density and confinement time and see when the plasma heats itself.',
        'facts': [('Plasma', 'about 150 million °C'), ('ITER’s aim', '500 MW from 50 MW of heating'), ('Fuel', 'deuterium and tritium'), ('Field', '5.3 T on the axis')],
        'body': [
            ('What it is', 'Fuse a nucleus of deuterium with one of tritium and you get helium, a neutron and 17.6 million electronvolts: about four times what fission gets per kilogram and ten million times what burning does. Deuterium comes from seawater; tritium is bred from lithium by the reactor’s own neutrons. The difficulty is making the nuclei meet. They repel each other, so the fuel has to be a plasma at well over a hundred million degrees, held away from every wall.'),
            ('How a tokamak holds it', 'A tokamak holds the plasma in a doughnut of magnetic field. Coils round the ring make a field the long way round; a current driven through the plasma itself adds a field the short way round; together the lines wind as helices on nested surfaces, and charged particles spiral along them without touching the walls. The plasma has to be hot enough, dense enough and held long enough at once: the triple product. ITER, being built in France, is meant to reach a gain of ten, getting 500 megawatts of fusion from 50 megawatts of heating, in pulses of several minutes.'),
            ('Why it needs a plan', 'Fusion has been thirty years away for seventy years, and much of the reason is money: the budgets that would have built the machines on the timetable physicists asked for in the 1970s were never spent. The plants that follow ITER will be large, slow to build, safe and almost inexhaustible. They are the kind of investment a society makes for its grandchildren, which is why markets keep putting it off.'),
        ],
    },
    {
        'slug': 'world-grid', 'fx': 'grid', 'title': 'The world grid', 'kick': 'Energy',
        'lede': 'Somewhere it is always day. Wire the deserts and the windy seas of every continent together and the night side of the planet can run on sunlight from the day side.',
        'cap': 'The Earth turning under the Sun, with solar fields in eight deserts and wind farms on five windy coasts and plains, feeding eleven regions of demand sized from 2024’s real consumption. Red lines are power on the move through HVDC cables. Change the mix and the storage, and switch the world grid off to see each region left on its own. One second is one hour.',
        'facts': [('World electricity, 2024', 'about 30,900 TWh'), ('Average draw', 'about 3.5 TW'), ('Desert to power it all', 'about 140,000 km²'), ('HVDC loss', 'about 3.5% per 1,000 km')],
        'body': [
            ('What it is', 'The world used about 30,000 terawatt-hours of electricity in 2024, an average of three and a half terawatts. All of it could come from solar panels on about 140,000 square kilometres of desert, less than one and a half per cent of the Sahara. The trouble with sunlight is the night, and the trouble with wind is the calm. Both shrink the bigger the area you draw from: at any moment half the planet is in daylight, and somewhere the wind is blowing.'),
            ('How it works', 'Long lines run on high-voltage direct current, which loses about three and a half per cent per thousand kilometres, much less than alternating current over the same distance. China already runs a line at 1,100 kilovolts over about 3,300 kilometres. A world grid would join the continents with lines like it, so that the Sahara’s afternoon lights Europe’s evening and Australia’s morning reaches Asia. Storage covers what the cables cannot. Turn the world grid off in the simulation and watch each region run short in its own night.'),
            ('Why it needs a plan', 'The technology exists; what is missing is the politics. A world grid means power crossing borders that states treat as frontiers and markets treat as profit centres, and it means building the lines before anyone can sell through them. It is an engineering problem for a united humanity and an impossible one for a divided one.'),
        ],
    },
]


def proj_page(B, p):
    v = B._v
    sec = p['fx'] == 'europa'
    stage = (f'<div class="fx-wrap{" fx-two" if sec else ""}"><canvas class="fx-gl" aria-label="{B.esc(p["title"])}, a live simulation"></canvas>'
             + ('<canvas class="fx-sec" aria-label="A section through the ice shell"></canvas>' if sec else '') +
             f'<img class="fx-still" src="/assets/futures/{p["slug"]}.webp" alt="" loading="lazy"></div>')
    facts = ''.join(f'<div><span>{B.esc(k)}</span><b>{B.esc(v2)}</b></div>' for k, v2 in p['facts'])
    body = ''.join(f'<section class="fx-sec-t"><h2 class="dk-h2">{B.esc(h)}</h2><p>{B.esc(t)}</p></section>' for h, t in p['body'])
    import blueprints
    svg, calls = blueprints.SHEETS[p['fx']]()
    bp = (f'<section class="fx-bp"><h2 class="dk-h2">Blueprint: how it works</h2><div class="fx-bp-sheet">{svg}</div>'
          f'<ol class="fx-bp-list">' + ''.join(f'<li>{B.esc(c)}</li>' for c in calls) + '</ol></section>')
    others = ''.join(f'<a href="/futures/{q["slug"]}/"><img src="/assets/futures/{q["slug"]}.webp" alt="" loading="lazy"><span><small>{B.esc(q["kick"])}</small>{B.esc(q["title"])}</span></a>'
                     for q in PROJECTS if q is not p)
    html = f"""<div class="dk-main fx-page">
  <section class="dk-hero" style="padding-bottom: 28px">
    <p class="dk-kick">{B.dm()}Futures · {B.esc(p['kick'])}{B.dm()}</p>
    <h1 class="dk-h1">{B.esc(p['title'])}</h1>
    <p class="dk-lede">{B.esc(p['lede'])}</p>
  </section>
  <figure class="fx s-figx" data-fx="{p['fx']}">{stage}<figcaption><b>Simulation</b> {B.esc(p['cap'])}</figcaption><ul class="fx-key">{''.join(f'<li>{B.esc(k)}</li>' for k in KEYS[p['fx']])}</ul></figure>
  <div class="fx-facts">{facts}</div>
  {bp}
  {body}
  <section class="fx-more"><h2 class="dk-h2">The other futures</h2><div class="fx-cards">{others}</div></section>
</div>
<script src="/assets/futures.js?v={v('assets/futures.js')}" defer></script>"""
    head = (f'<link rel="stylesheet" href="/assets/sheet.css?v={v("assets/sheet.css")}"><link rel="stylesheet" href="/assets/futures.css?v={v("assets/futures.css")}">')
    out = B.page(f"{p['title']} · Futures · Technical Invariance Authority", p['lede'], f"/futures/{p['slug']}/", html, script=False, active='Futures', head=head, og=f"/assets/og/futures-{p['slug']}.jpg" if (ROOT / 'assets' / 'og' / f"futures-{p['slug']}.jpg").exists() else None)
    d = ROOT / 'futures' / p['slug']; d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')


def index_page(B):
    v = B._v
    cards = ''.join(f'<a class="fx-big" href="/futures/{p["slug"]}/"><img src="/assets/futures/{p["slug"]}.webp" alt="" loading="lazy">'
                    f'<span class="fx-n">{i:02d}</span><span class="fx-t"><small>{B.esc(p["kick"])}</small><b>{B.esc(p["title"])}</b><em>{B.esc(p["lede"])}</em></span></a>'
                    for i, p in enumerate(PROJECTS, 1))
    html = f"""<div class="dk-main fx-page">
  <section class="dk-hero" style="padding-bottom: 28px">
    <p class="dk-kick">{B.dm()}Futures{B.dm()}</p>
    <h1 class="dk-h1">What a planned humanity could build</h1>
    <p class="dk-lede">Projects too big, too slow and too unprofitable for capital ever to start: catching the light of the Sun, taking the mining off the Earth, giving Mars air and water, repairing the climate, living under the ice of Europa and inside spinning worlds, climbing a rope to orbit, burning seawater in a magnetic bottle, wiring the planet’s deserts together. Each is a live simulation with a blueprint and the real figures beside it.</p>
  </section>
  <div class="fx-grid">{cards}</div>
  <p class="fx-note">The simulations are pictures of how these projects could go, built on published figures; where they compress time or distance to make something visible, the caption says so.</p>
</div>"""
    head = f'<link rel="stylesheet" href="/assets/sheet.css?v={v("assets/sheet.css")}"><link rel="stylesheet" href="/assets/futures.css?v={v("assets/futures.css")}">'
    out = B.page('Futures · Technical Invariance Authority', 'Megaprojects for a planned humanity, as live simulations with real figures.', '/futures/', html, script=False, active='Futures', head=head, og='/assets/og/futures-dyson-swarm.jpg')
    (ROOT / 'futures').mkdir(exist_ok=True)
    (ROOT / 'futures' / 'index.html').write_text(out, encoding='utf-8')


def build():
    import build_archive as B
    for p in PROJECTS:
        proj_page(B, p)
    index_page(B)


if __name__ == '__main__':
    build()
