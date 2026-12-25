// The stylesheets of two looks: Red corridor (look.css) and Invariance (look.css again, under its own name, then one.css). Written nested, flattened here for older browsers.
import { build } from 'esbuild';
import { readFileSync } from 'node:fs';
const base = readFileSync('look.css', 'utf8'), one = base.replaceAll('html[data-sig]', 'html[data-one]') + readFileSync('one.css', 'utf8');
for (const [css, out] of [[base, 'look.css'], [one, 'one.css']])
  await build({ stdin: { contents: css, loader: 'css', resolveDir: '.' }, bundle: true, external: ['/assets/*'], target: ['chrome100', 'safari15', 'firefox100'], outfile: '../../assets/' + out });
