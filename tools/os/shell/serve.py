"""The part of the site that's on the stick, served to this computer only. Anything that isn't here is sent on to the real one."""
import http.server
import os
import sys
ROOT = sys.argv[1]


class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'text/javascript', '.wasm': 'application/wasm', '.webp': 'image/webp', '.woff2': 'font/woff2', '.json': 'application/json', '.bin': 'application/octet-stream'}
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
    def end_headers(self): self.send_header('Cache-Control', 'no-cache'); super().end_headers()
    def send_head(self):
        p = self.translate_path(self.path)
        if os.path.isfile(p) or os.path.isfile(os.path.join(p, 'index.html')): return super().send_head()
        if self.path.startswith(('/assets/', '/api/', '/carry/')): self.send_error(404); return None
        self.send_response(302); self.send_header('Location', 'https://invariancetech.info' + self.path); self.send_header('Content-Length', '0'); self.end_headers(); return None


http.server.ThreadingHTTPServer(('127.0.0.1', 7070), H).serve_forever()
