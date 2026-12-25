// The default look's stylesheet: written nested in look.css, flattened here for older browsers.
import { build } from 'esbuild';
await build({ entryPoints: ['look.css'], bundle: true, external: ['/assets/*'], target: ['chrome100', 'safari15', 'firefox100'], outfile: '../../assets/look.css' });
