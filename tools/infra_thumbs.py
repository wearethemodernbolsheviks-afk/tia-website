"""The small pictures on /atlas/infrastructure/, drawn by the page itself. Run by hand after changing a model:
    pip install playwright pillow && playwright install chromium && python3 tools/infra_thumbs.py [id id ...]
Writes assets/infra/thumbs/<id>.webp."""
import asyncio, base64, io, sys, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from PIL import Image
from playwright.async_api import async_playwright
ROOT = Path(__file__).resolve().parents[1]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def main(ids):
    srv = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT))); threading.Thread(target=srv.serve_forever, daemon=True).start()
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 1300, 'height': 900}, reduced_motion='reduce'); pg.set_default_timeout(120000)
        pg.on('pageerror', lambda e: print('page error:', e)); await pg.add_init_script('window.SHOT=1'); await pg.goto(f'http://127.0.0.1:{srv.server_port}/atlas/infrastructure/', wait_until='domcontentloaded'); await pg.add_style_tag(content='.if-mod{width:600px!important;height:600px!important}'); await pg.evaluate("document.getElementById('if-mod').scrollIntoView()"); await pg.wait_for_function('window.TIAInfra')
        await pg.wait_for_timeout(800); every = await pg.evaluate("JSON.parse(document.getElementById('if-data').textContent).places.map(o=>o.id)"); out = ROOT / 'assets/infra/thumbs'; out.mkdir(parents=True, exist_ok=True)
        for i in ids or every:
            u = await pg.evaluate("i=>{const o=JSON.parse(document.getElementById('if-data').textContent).places.find(x=>x.id===i);TIAInfra.size();return TIAInfra.now(o).toDataURL('image/png')}", i)
            Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).resize((300, 300), Image.LANCZOS).save(out / f'{i}.webp', quality=82)
        print(len(ids or every), 'pictures'); await b.close()
asyncio.run(main(sys.argv[1:]))
