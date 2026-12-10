"""/safety/photos/: the photo cleaner. Strips metadata and covers faces in the browser; see assets/scrub.js."""
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

CSS = """
.sc { display: grid; gap: 18px; }
.sc-drop { display: grid; place-items: center; gap: 10px; padding: 40px 20px; border: 2px dashed rgba(241,238,234,.3); text-align: center; cursor: pointer; font: 400 14px/1.5 var(--mono, monospace); color: #EDE6DC; }
.sc-drop.on, .sc-drop:hover { border-color: #FF4FA3; color: #fff; }
.sc-drop b { font: 600 18px/1.3 var(--mono, monospace); letter-spacing: .06em; text-transform: uppercase; }
.sc-drop input { position: absolute; width: 1px; height: 1px; opacity: 0; }
.sc-has .sc-drop { padding: 14px 20px; }
.sc-stage { display: none; } .sc-has .sc-stage { display: grid; gap: 12px; }
.sc-stage canvas { display: block; max-width: 100%; cursor: crosshair; touch-action: none; border: 1px solid rgba(241,238,234,.25); background: #111; }
.sc-tools { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.sc-tools button { font: 400 12px/1 var(--mono, monospace); letter-spacing: .1em; text-transform: uppercase; padding: 10px 14px; background: transparent; color: #EDE6DC; border: 1px solid rgba(241,238,234,.4); cursor: pointer; }
.sc-tools button[aria-pressed="true"] { border-color: #FF4FA3; color: #FF4FA3; }
.sc-tools label { font: 400 12px/1.3 var(--mono, monospace); color: #EDE6DC; display: flex; gap: 6px; align-items: center; }
#sc-n { font: 400 12px/1.4 var(--mono, monospace); color: rgba(241,238,234,.65); }
.sc-found ul { list-style: none; margin: 8px 0 0; padding: 0; display: grid; gap: 4px; }
.sc-found li { font: 400 13px/1.45 var(--mono, monospace); color: #EDE6DC; } .sc-found li span { display: inline-block; min-width: 190px; color: rgba(241,238,234,.6); }
.sc-h { font: 400 14px/1.5 var(--mono, monospace); color: #EDE6DC; margin: 0; } .sc-red, .sc-found li.sc-red { color: #FF4F4F !important; }
.sc-warn { font: 400 14px/1.5 var(--serif); color: #F2C14E; }
.sc-out { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; } .sc-ok { font: 400 13px/1.4 var(--mono, monospace); color: #34CFB0; }
.sc-note { font: 400 16px/1.6 var(--serif); color: #EDE6DC; } .sc-note li { margin-bottom: 6px; }
"""


def build(B):
    v = B._v
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap">
    <p class="dk-kick">{B.dm()}Act · Photo cleaner{B.dm()}</p>
    <h1 class="dk-h1">Clean a photo before you post it</h1>
    <p class="dk-lede">Phones write where and when a photo was taken, and on what, into the file itself. This page takes all of that out and lets you cover faces, tattoos and anything else that could identify someone. It all happens in this tab: the photo never leaves your device.</p>
  </section>
  <section class="dk-sec ab-wrap">
    <div class="sc" id="sc-app">
      <label class="sc-drop" id="sc-drop"><b>Choose a photo</b><span>or drop it here, or paste it. JPEG or PNG.</span><input type="file" id="sc-file" accept="image/*"></label>
      <div class="sc-found" id="sc-found" aria-live="polite"></div>
      <div class="sc-stage">
        <div class="sc-tools" id="sc-tools">
          <button type="button" data-a="pix" aria-pressed="true">Pixelate</button><button type="button" data-a="black" aria-pressed="false">Black box</button>
          <button type="button" data-a="undo">Undo</button><button type="button" data-a="auto" hidden>Find faces</button>
          <label><input type="checkbox" id="sc-small" checked> Shrink to 2048 px</label>
          <button type="button" data-a="save" style="border-color:#FF4FA3;color:#FF4FA3">Make the clean copy</button>
          <span id="sc-n"></span>
        </div>
        <div><canvas id="sc-cv"></canvas></div>
        <div class="sc-out" id="sc-out"></div>
      </div>
    </div>
  </section>
  <section class="dk-sec ab-wrap"><div class="ab-prose sc-note">
    <h2>What it does, and what it can’t</h2>
    <ul>
      <li>The clean copy is drawn fresh and saved as a new JPEG, so none of the original file’s hidden data comes with it: location, time, camera and serial numbers, editing history, captions. The page checks the new file and tells you.</li>
      <li>Pixelation adds random noise, so the blocks cannot be sharpened back into a face. A black box is safer still. Blurring, which this page does not do, can sometimes be undone.</li>
      <li>It cannot clean what is in the picture itself. Look for faces in the background, reflections in windows and glasses, tattoos, distinctive clothes, name badges, street signs, shop fronts, number plates and screens.</li>
      <li>Ask people before you post them. If they say no, cover them or leave the photo out.</li>
      <li>Signal also strips location data from photos you send: sending a photo to yourself and saving the copy works too.</li>
    </ul>
    <p><a href="/safety/">Going to a protest</a> · <a href="/share/">Share a text offline</a></p>
  </div></section>
</div>
<script src="/assets/scrub.js?v={v('assets/scrub.js')}" defer></script>"""
    out = B.page('Photo cleaner · TIA', 'Strip the location and camera data from a photo and cover faces, entirely in your browser. Nothing is uploaded.',
                 '/safety/photos/', body, css=B.ABOUT_CSS + CSS, script=False, active=None)
    d = ROOT / 'safety' / 'photos'; d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')
