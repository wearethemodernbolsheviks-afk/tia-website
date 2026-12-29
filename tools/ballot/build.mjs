// Bundles the ballot into /assets/ballot and /ballot. It borrows its libraries from tools/rooms: run npm ci there first.
import { build } from '../rooms/node_modules/esbuild/lib/main.js'; import { createHash } from 'node:crypto'; import { writeFileSync, mkdirSync, readFileSync } from 'node:fs';
const OUT = '../../assets/ballot/'; mkdirSync(OUT, { recursive: true }); mkdirSync('../../ballot', { recursive: true });
const lic = '/* Secret ballot, Technical Invariance Authority. MIT. Source: tools/ballot in the site repository. Contains noble-curves and noble-hashes (MIT, Paul Miller) and QR Code generator (MIT, Project Nayuki). */\n';
const js = lic + (await build({ entryPoints: ['src/app.js'], bundle: true, minify: true, format: 'iife', target: 'es2022', write: false, legalComments: 'none' })).outputFiles[0].text, css = (await build({ entryPoints: ['src/app.css'], bundle: true, minify: true, write: false, external: ['/assets/*'] })).outputFiles[0].text;
const h = (s) => 'sha384-' + createHash('sha384').update(s).digest('base64'), v = (s) => createHash('sha256').update(s).digest('hex').slice(0, 10), theme = readFileSync('../../assets/rooms/theme.js', 'utf8');
writeFileSync(OUT + 'app.js', js); writeFileSync(OUT + 'app.css', css);
writeFileSync('../../ballot/index.html', `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data:; connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="referrer" content="no-referrer"><title>Secret ballot</title>
<meta name="description" content="Hold a vote where nobody can tell who voted for what, and where anybody on the list can check the count. Free, no accounts.">
<link rel="canonical" href="https://invariancetech.info/ballot/"><link rel="icon" href="/favicon.ico"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:title" content="Secret ballot"><meta property="og:description" content="A vote nobody can trace and anybody can check."><meta property="og:type" content="website"><meta property="og:url" content="https://invariancetech.info/ballot/">
<script src="/assets/rooms/theme.js?v=${v(theme)}" integrity="${h(theme)}"></script><link rel="stylesheet" href="/assets/ballot/app.css?v=${v(css)}" integrity="${h(css)}">
</head><body>
<main id="app"><noscript>The ballot does its counting in your browser, so it needs JavaScript.</noscript></main><div id="flash" role="status" hidden></div>
<script src="/assets/ballot/app.js?v=${v(js)}" integrity="${h(js)}"></script>
</body></html>
`); console.log('app.js', js.length, 'css', css.length);
