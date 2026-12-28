// Bundles Mass, the public board, into /assets/mass and /mass. Run: npm ci && npm run build   (the server side is worker/mass.js; npm test plays several people against it)
import { build } from 'esbuild'; import { createHash } from 'node:crypto'; import { writeFileSync, mkdirSync } from 'node:fs';
const OUT = '../../assets/mass/'; mkdirSync(OUT, { recursive: true }); mkdirSync('../../mass', { recursive: true });
const js = '/* Mass, Technical Invariance Authority. MIT. Source: tools/mass in the site repository. */\n' + (await build({ entryPoints: ['src/app.js'], bundle: true, minify: true, format: 'iife', target: 'es2020', write: false, legalComments: 'none' })).outputFiles[0].text;
const css = (await build({ entryPoints: ['src/app.css'], bundle: true, minify: true, write: false, external: ['/assets/*'] })).outputFiles[0].text, theme = "try{var u=JSON.parse(localStorage.getItem('tia-ui')||'{}').theme;if(/^contrast$/.test(u))document.documentElement.setAttribute('data-theme',u)}catch(e){}";
const v = (s) => createHash('sha256').update(s).digest('hex').slice(0, 10); writeFileSync(OUT + 'app.js', js); writeFileSync(OUT + 'app.css', css); writeFileSync(OUT + 'theme.js', theme);
const D = 'A public board where votes move posts up and down, and nothing else does. No e-mail, no phone number, and everything the moderators do is on record.';
writeFileSync('../../mass/index.html', `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' blob: data:; media-src 'self' blob:; connect-src 'self' ws://localhost:* ws://127.0.0.1:*; manifest-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#050607"><meta name="referrer" content="no-referrer"><title>Mass</title><meta name="description" content="${D}">
<link rel="canonical" href="https://invariancetech.info/mass/"><link rel="icon" href="/assets/mass/icon-192.png"><link rel="apple-touch-icon" href="/assets/mass/icon-192.png"><link rel="manifest" href="/assets/mass/app.webmanifest">
<meta property="og:title" content="Mass"><meta property="og:description" content="${D}"><meta property="og:image" content="https://invariancetech.info/assets/mass/card.jpg"><meta name="twitter:card" content="summary_large_image">
<script src="/assets/mass/theme.js?v=${v(theme)}"></script><link rel="stylesheet" href="/assets/mass/app.css?v=${v(css)}"></head>
<body><nav id="nav" aria-label="Mass"></nav><div id="field"></div><main id="app"><noscript>Mass needs JavaScript. The rest of the site doesn’t: <a href="/">go there</a>.</noscript></main><div id="flash" role="status" hidden></div>
<script src="/assets/mass/app.js?v=${v(js)}"></script></body></html>
`);
writeFileSync(OUT + 'app.webmanifest', JSON.stringify({ name: 'Mass', short_name: 'Mass', id: '/mass/', start_url: '/mass/', scope: '/mass/', display: 'standalone', background_color: '#050607', theme_color: '#050607', description: D, categories: ['social', 'news'], icons: [{ src: '/assets/mass/icon-192.png', sizes: '192x192', type: 'image/png' }, { src: '/assets/mass/icon-512.png', sizes: '512x512', type: 'image/png' }, { src: '/assets/mass/icon-mask.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' }], shortcuts: [{ name: 'Post something', url: '/mass/?v=write' }, { name: 'New', url: '/mass/?sort=new' }] }, null, 1));
console.log('app.js', js.length, 'css', css.length);
