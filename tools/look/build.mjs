// The stylesheet of the Invariance look: base.css, then one.css. Written nested, flattened here for older browsers.
import { build } from 'esbuild';
import { readFileSync } from 'node:fs';
await build({ stdin: { contents: readFileSync('base.css', 'utf8') + readFileSync('one.css', 'utf8'), loader: 'css', resolveDir: '.' }, bundle: true, external: ['/assets/*'], target: ['chrome100', 'safari15', 'firefox100'], outfile: '../../assets/one.css' });
