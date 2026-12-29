// node snapshot.mjs <active.tle>   keeps the imaging satellites' orbits for the first look, before the fresh ones arrive (/api/orbits)
import { readFileSync, writeFileSync } from 'node:fs'; import { pick, eye } from './src/eyes.js';
const p = pick(readFileSync(process.argv[2], 'utf8')); writeFileSync('../../assets/play/orbits.txt', p.flat().join('\n') + '\n'); const by = {}; p.forEach(([n]) => { const k = eye(n).who; by[k] = (by[k] || 0) + 1; }); console.log(p.length, by);
