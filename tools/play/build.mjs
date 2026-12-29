// Night Shift, Swarm and Who's Watching: bundled into /assets/play and one page each. Run: npm ci && npm run build
import { build } from 'esbuild'; import { createHash } from 'node:crypto'; import { writeFileSync, mkdirSync, existsSync } from 'node:fs';
const OUT = '../../assets/play/'; mkdirSync(OUT, { recursive: true }); const v = (s) => createHash('sha256').update(s).digest('hex').slice(0, 10);
const P = { night: ['night-shift', 'Night shift', 'You’re alone at an early-warning desk and the screen says missiles are coming. Six nights, five of them real.'], swarm: ['swarm', 'Swarm', 'Take Mercury apart, ring the sun with mirrors, and keep the people who do it on your side for three hundred years.'], watch: ['watching', 'Who’s watching', 'Real satellites, where they are right now, and which of them can photograph the place you live.'], lights: ['lights-out', 'Lights out', 'In 1986 a night assistant notices that a star has gone missing. It takes twelve hundred years and nine people to find out where it went.'] };
for (const [k, [dir, name, desc]] of Object.entries(P)) {
  if (!existsSync(`src/${k}.js`)) continue;
  const js = '/* ' + name + ', Technical Invariance Authority. MIT. Source: tools/play in the site repository. */\n' + (await build({ entryPoints: [`src/${k}.js`], bundle: true, minify: true, format: 'iife', target: 'es2022', write: false })).outputFiles[0].text, css = (await build({ entryPoints: [`src/${k}.css`], bundle: true, minify: true, write: false, external: ['/assets/*'] })).outputFiles[0].text;
  writeFileSync(OUT + k + '.js', js); writeFileSync(OUT + k + '.css', css); mkdirSync('../../' + dir, { recursive: true });
  writeFileSync(`../../${dir}/index.html`, `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data: blob:; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#070102"><title>${name} · Technical Invariance Authority</title>
<meta name="description" content="${desc}">
<link rel="canonical" href="https://invariancetech.info/${dir}/"><link rel="icon" type="image/png" href="/assets/favicon_32.png?v=3"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:title" content="${name}"><meta property="og:description" content="${desc}"><meta property="og:type" content="website"><meta property="og:url" content="https://invariancetech.info/${dir}/"><meta property="og:image" content="https://invariancetech.info/assets/play/${k}.png"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/fonts/fonts.css"><link rel="stylesheet" href="/assets/play/${k}.css?v=${v(css)}"></head>
<body><canvas id="art" aria-hidden="true"></canvas><div class="tube"></div>${k === 'watch' ? '<canvas id="lab" aria-hidden="true"></canvas>' : ''}
<header class="bar"><a href="/">Technical Invariance Authority</a><span class="gap"></span><button type="button" id="snd" aria-pressed="false">Sound off</button></header>
<main id="ui"><noscript><p style="position:fixed;top:120px;left:24px">${name} needs JavaScript. <a href="/">The rest of the site</a> doesn’t.</p></noscript></main>
<script src="/assets/play/${k}.js?v=${v(js)}"></script></body></html>
`); console.log(k, js.length, css.length);
}
