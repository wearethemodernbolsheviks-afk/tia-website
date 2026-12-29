"""Futures: megaprojects for a planned humanity, each a live simulation (assets/futures.js) with its figures and a short
account of what it would take. Writes futures/index.html and futures/<slug>/index.html.
Run from build_archive.py after the other pages, or alone:  python3 tools/build_futures.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

KEYS = {'oneill': ['Size, spin and the gravity read-outs exact for the radius chosen', 'Spin at its true rate times the Time setting', 'Mirrors open and close once a simulated day, much sped up', 'Land, towns and clouds modelled, not mapped'], 'elevator': ['Earth, station and counterweight heights to scale; the tether drawn far thicker than it is', 'Taper from the rotating-frame potential, safety factor 2', 'The climber: one second is six hours; the Earth’s turning slowed', 'Release fates are exact two-body orbits'], 'tokamak': ['Dimensions after ITER: R = 6.2 m, a = 2.0 m, κ = 1.7', 'Fusion rate: Bosch and Hale (1992); flat profiles, Zeff = 1.7', 'A 0-D estimate: ITER’s own design point is Q = 10', 'Field-line pitch illustrative, q from about 1 to 3'], 'grid': ['Demand: Ember, 2024; the four smallest regions share the remaining 28% equally', 'Sun position exact for an equinox; solar output follows the Sun’s height', 'Wind varies slowly round its average; firm power covers what the shares leave', 'HVDC: 3.5% per 1,000 km plus 1.5% at the converters'], 'dyson': ["The Sun to size; the swarm's distances compressed unless True distances is on", "Periods follow Kepler's third law, T² = a³", 'Collectors face the Sun: bright from its side, black from behind', 'Each point stands for many square kilometres of film'], 'belt': ['Orbits and periods to scale', 'The Sun and planets drawn about 1,000× too big', "Freighters fly true Hohmann ellipses, placed by Kepler's equation", "The gaps sit at Jupiter's 3:1, 5:2 and 7:3 resonances"], 'mars': ['Axial tilt 25.19°, day 24 h 37 min', 'Terrain modelled, not mapped: the named features are at their true coordinates', 'Relief not to vertical scale', 'The thousand years are one possible schedule, not a forecast'], 'earth': ['Real coastlines; axial tilt 23.44°', 'The shade drawn at 4 Earth radii (really 235) and its dimming shown 6× stronger', 'Warming is the equilibrium response, about 3 °C per doubling of CO₂', 'Ice and desert changes are illustrative'], 'europa': ['Tidally locked: the same face always towards Jupiter', 'Jupiter at its true apparent size, about 12° across', "Day and night follow the 3.55-day orbit, with an eclipse in Jupiter's shadow each time round", 'Cracks and chaos modelled; Conamara, Pwyll and Thera at their true places'], 'warp': ['Bubble shape after Alcubierre (1994); blue marks contraction, red expansion', 'What a passenger would really see is an open research question', 'Journey times are exact for the speed chosen; the drive itself is hypothetical']}

KEYS.update({'venus': ['Temperature and pressure: the Venus International Reference Atmosphere, rounded', 'Lift: carbon dioxide against air at the same pressure and temperature', 'Envelope drawn to the size the mass needs, within limits', 'Clouds and light modelled, not mapped'],
             'moon': ['Exit speed exact: v² = 2aL; orbit and escape speeds for the real Moon', 'Payloads fly at true speed; their climb as the ground curves away drawn 25 times higher', 'Craters and base modelled; Earth at its true size in the sky', 'Drive efficiency taken as 80%'],
             'sahara': ['Real coastlines; plants and oases at real places', 'Irrigation at one metre of water a year; green patches drawn 2.5 times wider than their area', 'Pumping: lift to 400 m at 80%, friction 0.1 kWh/m³ per 100 km, assumed', 'Carbon: 5.5 t CO₂ per hectare a year for growing dryland forest, assumed'],
             'rail': ['Cities at their real places; track 15% longer than the great circle', 'Trains average 80% of top speed; one second is one hour', 'Energy: 0.03 kWh plus a drag term rising with the square of speed', 'Lines drawn as great circles; real routes would follow the land']})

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
    {
        'slug': 'venus-cloud-cities', 'fx': 'venus', 'title': 'Cities in the clouds of Venus', 'kick': 'Habitat',
        'lede': 'Fifty kilometres above the furnace of its surface, Venus has the most Earth-like air pressure and temperature anywhere in the solar system off the Earth. A city could float there, held up by the very air its people breathe.',
        'cap': 'A floating town at the altitude you choose, its envelope sized to lift the mass you set, above the sulphuric acid cloud deck streaming past in the planet’s super-rotating wind. The read-outs use the reference atmosphere of Venus: move the altitude and watch the temperature, pressure and lift change.',
        'facts': [('Surface', 'about 465 °C and 92 bar'), ('At 50–56 km', 'about 1 to 0.4 bar, 75 to 25 °C'), ('Gravity', '0.9 g'), ('Sunlight', 'about 2,600 W/m² above the clouds')],
        'body': [
            ('What it is', 'Venus is almost the Earth’s size and has almost its gravity, but its surface is hot enough to melt lead under an atmosphere ninety times heavier than ours. Go up, though, and it cools and thins. Between about 50 and 56 kilometres the pressure is close to one bar and the temperature somewhere between a hot day and a mild one. The atmosphere is mostly carbon dioxide, which is heavier than our own air, so a balloon filled with breathable air floats in it, the way a helium balloon floats on Earth. The engineer Geoffrey Landis proposed floating colonies there in 2003, and NASA studied crewed airships for Venus in its HAVOC project.'),
            ('What it would take', 'The envelope is the town’s living space and its lifting gas at once. At 54 kilometres each cubic metre of air lifts about a third of a kilogram, so a hundred thousand tonnes needs an envelope of about three hundred million cubic metres, a ball over eight hundred metres across. The sulphuric acid in the clouds means acid-proof skins, already made from fluoropolymers like PTFE. Sunlight is stronger than on Earth and reflects up from the clouds below too; the wind carries the town round the planet every six days or so, so there is no three-month night. Carbon, oxygen, nitrogen and sulphur can all be taken from the air outside.'),
            ('Why it needs a plan', 'Nothing about a city on Venus pays: there is nothing there to sell back to Earth, and nobody will live in one within the lifetime of the people paying for it. It would be built, if it is built, because a humanity with the means decided that a second home in the solar system is worth having for its own sake.'),
        ],
    },
    {
        'slug': 'moon-base', 'fx': 'moon', 'title': 'A Moon base and its launch track', 'kick': 'Transport',
        'lede': 'On an airless world with a sixth of the Earth’s gravity you do not need rockets to get into space. A track of electromagnets a few kilometres long, run on sunlight, can throw lunar rock and water to wherever in space they are wanted.',
        'cap': 'A base on the lunar surface and its mass driver: a straight track of coils that accelerates buckets of cargo and lets them fly. Change the length and the acceleration and see whether the cargo falls back, goes into lunar orbit or leaves the Moon altogether. Payloads fly at their true speed; the Earth hangs in the sky at its true size.',
        'facts': [('Escape speed', '2.38 km/s'), ('Energy to escape', 'about 22 times less than from Earth'), ('Ice', 'in craters at the poles, found by LCROSS in 2009'), ('First mass driver', 'built at MIT in 1977')],
        'body': [
            ('What it is', 'A mass driver is a linear electric motor laid out as a track. Coils switch on in turn ahead of a bucket and pull it along, faster and faster, until it leaves the end of the track. On Earth the air would burn it and the gravity would need a speed of more than eleven kilometres a second. On the Moon there is no air, and 2.38 kilometres a second is enough to leave for good. Gerard O’Neill and Henry Kolm built a working model at MIT in 1977, as part of a plan to build space settlements out of lunar material.'),
            ('What it would take', 'At thirty times the Earth’s gravity, a ten-kilometre track gets cargo to escape speed in about eight seconds. That is too hard on people but fine for ore, water and metal, which is what the base would export. Each kilogram needs less than one kilowatt-hour, so a hundred thousand tonnes a year takes about twelve megawatts on average: a few hectares of solar panels at the poles, where there are ridges in near-permanent sunlight beside craters full of ice. The ice gives water, oxygen and rocket fuel; the rock gives oxygen, iron, aluminium, titanium and glass.'),
            ('Why it needs a plan', 'The Moon is the cheapest place in the inner solar system to get material up from, and almost everything people want to build in space is mass. But the first track costs everything and earns nothing until the factories that use its cargo exist. It only makes sense as one step in a plan for decades of building beyond the Earth.'),
        ],
    },
    {
        'slug': 'greening-the-sahara', 'fx': 'sahara', 'title': 'Greening the Sahara', 'kick': 'Climate',
        'lede': 'Six thousand years ago the Sahara had lakes, grassland and hippopotamuses. Seawater turned fresh by solar-powered plants and piped inland could green a part of it again, and hold back the desert along the Sahel.',
        'cap': 'North Africa with desalination plants on three coasts, pipelines carrying fresh water inland to oases, and forest and fields growing round them, with a green wall along the Sahel. Set the amount of water and the energy each cubic metre takes, and see how much land turns green and how much power it all needs.',
        'facts': [('The Sahara', '9.2 million km²'), ('The Nile at Aswan', 'about 84 km³ a year'), ('World desalination', 'about 36 km³ a year'), ('Seawater reverse osmosis', 'about 3 to 4 kWh per m³')],
        'body': [
            ('What it is', 'Between about 11,000 and 5,000 years ago, a shift in the Earth’s orbit brought the monsoon north and the Sahara was green: rock paintings there show cattle and swimmers. Today it is the largest hot desert on Earth, but it sits between two seas and an ocean, and it gets more sunlight than anywhere. Reverse osmosis pushes seawater through membranes that let water through and hold salt back. It takes three or four kilowatt-hours a cubic metre, and the desert has the sunlight to make that power.'),
            ('What it would take', 'Two hundred cubic kilometres of water a year, more than twice the Nile, would irrigate about two hundred thousand square kilometres at a metre a year: around two per cent of the Sahara, an area the size of Senegal. That takes on the order of a thousand terawatt-hours of electricity a year, from about five thousand square kilometres of solar panels. The salt that comes back has to be put back into the sea carefully, spread out so it does not kill the water near the outfalls. The African Union’s Great Green Wall, launched in 2007, already aims to restore a hundred million hectares across the Sahel by 2030.'),
            ('Why it needs a plan', 'Water pumped across a desert for trees does not make a profit; it makes soil, shade, rain and a living for the people of the Sahel, over decades. Today the Great Green Wall is far behind its target for lack of money. Greening the desert is the kind of work a planned economy would do as a matter of course, and a market never.'),
        ],
    },
    {
        'slug': 'world-rail', 'fx': 'rail', 'title': 'World high-speed rail', 'kick': 'Transport',
        'lede': 'Lisbon to Beijing in under two days, Cairo to Cape Town in a day and a half, by trains that use a small fraction of the energy of flying. Most of the technology is in service today; what is missing is the network.',
        'cap': 'A high-speed network joining Europe, Asia, Africa and the Americas, with trains running along it. Set the top speed, up to maglev speeds, and the minutes spent at each city, and read off the journey times and the energy per passenger. One second is one hour.',
        'facts': [('China’s network', 'about 48,000 km'), ('Beijing–Shanghai', '1,318 km in about 4½ hours'), ('Fastest run', 'maglev, 603 km/h in 2015'), ('Against flying', 'roughly a tenth of the energy per passenger')],
        'body': [
            ('What it is', 'High-speed rail is a mature technology: Japan opened the first line in 1964, and China has built a network of about 48,000 kilometres since 2008, more than the rest of the world together. Trains at 300 to 350 kilometres an hour beat planes door to door up to about a thousand kilometres. Maglev trains float on magnets and go faster still; a Japanese test train reached 603 kilometres an hour in 2015, and the line it is for, from Tokyo to Nagoya, is being built.'),
            ('What it would take', 'The network drawn here runs to about 69,000 kilometres, joining the big cities of four continents, with two tunnels at the narrow places, under the Strait of Gibraltar and through the Darién, and a line that follows the old Trans-Siberian. China built two-thirds of that length in about fifteen years. Run on renewable electricity, the trains would replace most flights under two thousand kilometres and a good share of freight by air and road.'),
            ('Why it needs a plan', 'A line across Siberia or the Sahel will not pay back its builders within any time a bank cares about, and a world network crosses dozens of borders whose states would rather compete than connect. Where networks have been built fast, it has been by planning: of land, of money and of industry. A world network would need that planning on a world scale.'),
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
    cards = ('<a class="fx-big" href="/lights-out/"><img src="/assets/play/lights-card.png" alt="" loading="lazy"><span class="fx-n">00</span><span class="fx-t"><small>A game in nine chapters</small><b>Lights out</b>'
             '<em>In 1986 a night assistant notices that a star has gone missing. It takes twelve hundred years and nine people to find out where it went.</em></span></a>') + cards
    html = f"""<div class="dk-main fx-page">
  <section class="dk-hero" style="padding-bottom: 28px">
    <p class="dk-kick">{B.dm()}Futures{B.dm()}</p>
    <h1 class="dk-h1">What a planned humanity could build</h1>
    <p class="dk-lede">Projects too big, too slow and too unprofitable for capital ever to start: catching the light of the Sun, taking the mining off the Earth, giving Mars air and water, repairing the climate, living under the ice of Europa, inside spinning worlds and in the clouds of Venus, climbing a rope to orbit, throwing cargo off the Moon, burning seawater in a magnetic bottle, wiring the planet’s deserts together, greening the Sahara and joining the continents by rail. Each is a live simulation with a blueprint and the real figures beside it.</p>
  </section>
  <div class="fx-grid">{cards}</div>
  <p class="fx-note">The simulations are pictures of how these projects could go, built on published figures; where they compress time or distance to make something visible, the caption says so.</p>
</div>"""
    head = f'<link rel="stylesheet" href="/assets/sheet.css?v={v("assets/sheet.css")}"><link rel="stylesheet" href="/assets/futures.css?v={v("assets/futures.css")}">'
    out = B.page('Futures · Technical Invariance Authority', 'Fourteen megaprojects for a planned humanity, from fusion and a world power grid to cities on Venus, each a live simulation with the real figures beside it.', '/futures/', html, script=False, active='Futures', head=head, og='/assets/og/futures-dyson-swarm.jpg')
    (ROOT / 'futures').mkdir(exist_ok=True)
    (ROOT / 'futures' / 'index.html').write_text(out, encoding='utf-8')


def build():
    import build_archive as B
    for p in PROJECTS:
        proj_page(B, p)
    index_page(B)


if __name__ == '__main__':
    build()
