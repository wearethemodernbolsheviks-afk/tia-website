// Bundles the app, the downloadable single-file copy and the stand-alone relay into /assets/rooms and /rooms. Run: npm ci && npm run build
import { build } from 'esbuild'; import { createHash } from 'node:crypto'; import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
const OUT = '../../assets/rooms/'; mkdirSync(OUT, { recursive: true }); mkdirSync('../../rooms', { recursive: true });
const none = ['@hpke/chacha20poly1305', '@hpke/dhkem-x448', '@hpke/ml-kem', '@noble/post-quantum', '@noble/ciphers'];   // other cipher suites, never loaded
const drop = { name: 'drop', setup(b) { b.onResolve({ filter: /^@(hpke|noble)\// }, (a) => none.some((n) => a.path.startsWith(n)) ? { path: a.path, namespace: 'none' } : null); b.onLoad({ filter: /.*/, namespace: 'none' }, () => ({ contents: 'throw new Error("suite not included")' })); } };
const js = (await build({ entryPoints: ['src/app.js'], bundle: true, minify: true, format: 'iife', target: 'es2022', write: false, plugins: [drop], legalComments: 'none' })).outputFiles[0].text;
const css = (await build({ entryPoints: ['src/app.css'], bundle: true, minify: true, write: false, external: ['/assets/*'] })).outputFiles[0].text;
const lic = '/* Council rooms, Technical Invariance Authority. MIT. Source: tools/rooms in the site repository. Contains ts-mls (MIT, Luka Jacobowitz), hpke-js (MIT, Ajitomi Daisuke), noble-curves and noble-hashes (MIT, Paul Miller), QR Code generator (MIT, Project Nayuki). */\n';
const h = (s, a) => createHash(a || 'sha256').update(s).digest('base64'), v = (s) => createHash('sha256').update(s).digest('hex').slice(0, 10);
const theme = "try{var u=JSON.parse(localStorage.getItem('tia-ui')||'{}').theme;if(/^(light|commune|contrast)$/.test(u))document.documentElement.setAttribute('data-theme',u)}catch(e){}";
const page = (head, csp, relay, tail) => `<!doctype html>
<html lang="en"${relay ? ` data-relay="${relay}"` : ''}><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; ${csp}; img-src data: blob: 'self'; connect-src 'self' https: wss: http://localhost:* ws://localhost:* http://127.0.0.1:* ws://127.0.0.1:*; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="referrer" content="no-referrer"><title>Council rooms</title>
<meta name="description" content="Private rooms that nobody owns: end-to-end encrypted, no accounts, and every change to a room decided by a vote of the people in it.">
${head}</head><body>
<aside id="side" hidden><div class="top"><a href="${relay}/">Technical Invariance Authority</a><b>Council rooms</b></div><div id="rooms"></div><div class="bot"><button type="button" id="new">Open or join a room</button></div></aside>
<main id="main"><noscript>Council rooms does its encryption in your browser, so it needs JavaScript.</noscript></main><div id="flash" role="status" hidden></div><div id="live" aria-live="polite"></div>
${tail}</body></html>
`;
const full = lic + js; writeFileSync(OUT + 'app.js', full); writeFileSync(OUT + 'app.css', css); writeFileSync(OUT + 'theme.js', theme);
writeFileSync('../../rooms/index.html', page(`<link rel="canonical" href="https://invariancetech.info/rooms/"><link rel="icon" href="/favicon.ico"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:title" content="Council rooms"><meta property="og:description" content="Private rooms that nobody owns. No accounts, no landlord, and the room decides by vote.">
<script src="/assets/rooms/theme.js?v=${v(theme)}" integrity="sha384-${h(theme, 'sha384')}"></script><link rel="stylesheet" href="/assets/rooms/app.css?v=${v(css)}" integrity="sha384-${h(css, 'sha384')}">\n`, "script-src 'self'; style-src 'self'; font-src 'self'", '', `<script src="/assets/rooms/app.js?v=${v(full)}" integrity="sha384-${h(full, 'sha384')}"></script>\n`));
const safe = full.replace(/<\/script/gi, '<\\/script'), bare = css.replace(/@font-face\{[^}]*\}/g, '');
const one = page(`<style>${bare}</style>\n`, `script-src 'sha256-${h(safe)}'; style-src 'sha256-${h(bare)}'`, 'https://invariancetech.info', `<script>${safe}</script>\n`); writeFileSync(OUT + 'council-rooms.html', one);
await build({ entryPoints: ['relay.mjs'], bundle: true, platform: 'node', format: 'esm', target: 'node22', outfile: OUT + 'relay.mjs', banner: { js: '// Council rooms relay, Technical Invariance Authority. MIT. Needs Node 22.13 or newer:  node relay.mjs' } });
const sum = (f) => { const b = readFileSync(OUT + f); return { sha256: createHash('sha256').update(b).digest('hex'), size: b.length }; };
writeFileSync(OUT + 'sums.json', JSON.stringify({ 'council-rooms.html': sum('council-rooms.html'), 'relay.mjs': sum('relay.mjs') }, null, 1)); console.log(JSON.parse(readFileSync(OUT + 'sums.json')), 'app.js', full.length, 'css', css.length);
