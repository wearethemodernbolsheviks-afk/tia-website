// The model files for Pluribus (/librarian/), passed on from Hugging Face through this address, because Hugging Face can't be
// reached from everywhere the site can. Only the files named here, only for our own page, and nothing about the question comes along:
// the model runs in the reader's browser. Ranges go through, so a download can use several connections and pick up where it stopped.
export const FILES = {
  'Qwen3-0.6B-Q4_K_M.gguf': 'unsloth/Qwen3-0.6B-GGUF', 'Qwen3-1.7B-Q4_K_M.gguf': 'unsloth/Qwen3-1.7B-GGUF',
  'Qwen3-4B-Q4_K_M.gguf': 'unsloth/Qwen3-4B-GGUF', 'Qwen3-8B-Q4_K_M.gguf': 'unsloth/Qwen3-8B-GGUF',
};
const MAKERS = { 'Qwen3-0.6B-Q4_K_M.gguf': 'lmstudio-community/Qwen3-0.6B-GGUF', 'Qwen3-1.7B-Q4_K_M.gguf': 'lmstudio-community/Qwen3-1.7B-GGUF', 'Qwen3-4B-Q4_K_M.gguf': 'lmstudio-community/Qwen3-4B-GGUF', 'Qwen3-8B-Q4_K_M.gguf': 'lmstudio-community/Qwen3-8B-GGUF' };
const no = (t, status) => new Response(t, { status, headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' } });

export async function modelRoute(request, url) {
  const name = url.pathname.slice('/api/model/'.length);
  if (!Object.hasOwn(FILES, name)) return no('No such model.', 404);
  if (request.method !== 'GET' && request.method !== 'HEAD') return no('Only reading.', 405);
  const from = request.headers.get('sec-fetch-site'); if (from && from !== 'same-origin' && from !== 'none') return no('These files are for this site’s own page.', 403);
  const ask = { 'user-agent': 'invariancetech.info' }, range = request.headers.get('range'); if (range && /^bytes=\d+-\d*$/.test(range)) ask.range = range;
  let last = 0;
  // the second copy only stands in at the start of a download. Two copies are never mixed in one file: the etag differs, and the reader starts again
  for (const repo of [FILES[name], MAKERS[name]]) {
    try {
      const r = await fetch(`https://huggingface.co/${repo}/resolve/main/${name}`, { method: request.method, headers: ask, redirect: 'follow' }); last = r.status;
      if (r.status === 416) return new Response(null, { status: 416, headers: { 'content-range': r.headers.get('content-range') || '' } });
      if (r.status !== 200 && r.status !== 206) { await r.body?.cancel(); continue; }
      const h = new Headers({ 'content-type': 'application/octet-stream', 'cache-control': 'private, no-store, no-transform', 'accept-ranges': 'bytes', 'x-content-type-options': 'nosniff', 'cross-origin-resource-policy': 'same-origin' });
      for (const k of ['content-length', 'content-range', 'etag', 'last-modified']) { const v = r.headers.get(k); if (v) h.set(k, v); }
      return new Response(r.body, { status: r.status, headers: h });
    } catch (e) {}
  }
  return no('The model couldn’t be fetched' + (last ? ` (${last})` : '') + '.', 502);
}
