# Petrograd

One night in 1917 that you can walk through (`/petrograd/`).

1. `prep.py STREETS.json` cuts the ground out of an Overpass file of every named street (© OpenStreetMap contributors, ODbL) and writes `assets/petrograd/city.json`, which is under the same licence.
2. `src/gl.js` draws everything in strokes, `src/mesh.js` builds the houses and landmarks, `src/props.js` the people and vehicles, `src/night.js` holds the stops and the quotations, `src/main.js` runs it, and `src/page.html` is the page with its sources.
3. `check.py REED.txt BRYANT.txt LENIN.txt` compares each quotation with its source. Run it after touching `night.js`.
4. `node build.mjs` puts it together.
