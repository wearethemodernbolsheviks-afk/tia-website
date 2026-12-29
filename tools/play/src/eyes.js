// Who owns the cameras. Each line: a test on the catalogue name, the owner, the owner's country, what it sees with, and the finest detail the
// owner advertises, in metres (the newest models; older ones in the same family see less). off: how far to the side it can look, in degrees.
export const EYES = [
  [/^FLOCK/, 'Planet', 'US', 'camera', 3, 4, 'About a hundred shoeboxes that photograph all the land on Earth nearly every day'],
  [/^SKYSAT/, 'Planet', 'US', 'camera', .5, 35], [/^PELICAN/, 'Planet', 'US', 'camera', .3, 40],
  [/^(LEGION|WORLDVIEW|GEOEYE)/, 'Vantor', 'US', 'camera', .3, 45, 'It used to be called Maxar'],
  [/^GLOBAL-\d/, 'BlackSky', 'US', 'camera', .35, 45], [/^CAPELLA/, 'Capella', 'US', 'radar', .5, 50], [/^UMBRA/, 'Umbra', 'US', 'radar', .16, 50],
  [/^ICEYE/, 'Iceye', 'Finland', 'radar', .16, 50, 'Some of these belong to other countries’ armies now'],
  [/^(PLEIADES|SPOT [67])/, 'Airbus', 'France', 'camera', .3, 45], [/^(TERRASAR|TANDEM)/, 'Airbus', 'Germany', 'radar', .25, 50],
  [/^(COSMO-SKYMED|CSG)/, 'Italian state and army', 'Italy', 'radar', .5, 50], [/^SAR-LUPE/, 'German army', 'Germany', 'radar', 0, 50],
  [/^JILIN/, 'Chang Guang', 'China', 'camera', .5, 40], [/^SUPERVIEW/, 'SpaceWill', 'China', 'camera', .3, 40], [/^BEIJING-3/, 'Twenty First Century', 'China', 'camera', .5, 40],
  [/^GAOFEN-(3|10R|12)/, 'Chinese state', 'China', 'radar', 1, 45], [/^GAOFEN-(?!4\b)/, 'Chinese state', 'China', 'camera', .8, 35], [/^YAOGAN/, 'Yaogan', 'China', 'secret', 0, 40, 'The official line is crops, surveys and disasters. Analysts abroad count them as military'],
  [/^(CARTOSAT|IRS-P5)/, 'Indian state', 'India', 'camera', .3, 35], [/^RISAT/, 'Indian state', 'India', 'radar', 1, 45],
  [/^(KONDOR)/, 'Russian state', 'Russia', 'radar', 1, 45], [/^(RESURS-P|KANOPUS)/, 'Russian state', 'Russia', 'camera', 1, 35],
  [/^(STRIX)/, 'Synspective', 'Japan', 'radar', .5, 45], [/^QPS/, 'iQPS', 'Japan', 'radar', .46, 45], [/^ALOS/, 'Japanese state', 'Japan', 'radar', 3, 45],
  [/^(ARIRANG-3\b|ARIRANG-2|KOMPSAT-3A|SPACEEYE)/, 'South Korea', 'South Korea', 'camera', .3, 35], [/^ARIRANG-5/, 'South Korea', 'South Korea', 'radar', .85, 45],
  [/^NUSAT/, 'Satellogic', 'Argentina', 'camera', 1, 25], [/^EROS/, 'ImageSat', 'Israel', 'camera', .3, 45], [/^GOKTURK/, 'Turkish army', 'Turkey', 'camera', .5, 35], [/^RADARSAT-2/, 'MDA', 'Canada', 'radar', 1, 45],
  [/^LANDSAT/, 'US state', 'US', 'camera', 15, 7, 'Free for anybody to use'], [/^SENTINEL-2/, 'European Union', 'Europe', 'camera', 10, 10, 'Free for anybody to use'], [/^SENTINEL-1/, 'European Union', 'Europe', 'radar', 5, 42, 'Free for anybody to use'],
].map(([re, who, land, by, res, off, note]) => ({ re, who, land, by, res, off, note }));
export const eye = (name) => EYES.find((e) => e.re.test(name));
export function pick(text) {                            // keep the imaging satellites out of a full list of orbits, and refuse anything that isn't one
  const L = text.split(/\r?\n/), out = []; for (let i = 0; i + 2 < L.length; i += 3) { const n = L[i].trim(), a = L[i + 1], b = L[i + 2]; if (!/^1 .{67}$/.test(a.trimEnd()) || !/^2 .{67}$/.test(b.trimEnd())) { i -= 2; continue; } if (eye(n) && +b.slice(52, 63) > 12.5) out.push([n.replace(/ *\(.*/, '').slice(0, 24), a.trimEnd(), b.trimEnd()]); } return out; }
