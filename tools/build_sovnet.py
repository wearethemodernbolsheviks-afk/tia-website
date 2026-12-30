"""/sovnet/: the browser, its downloads and what it can't do. For a new version, change content/sovnet.json: the page, and
/sovnet/version.json, which every copy of Sovnet reads once a day to see whether there's a newer one, are both made from it."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CSS = """
.sv-film { margin: 34px 0 0; } .sv-film video { display: block; width: 100%; aspect-ratio: 16 / 9; background: #0B0A09; }
.sv-film figcaption { margin-top: 10px; font: 14px/1.5 var(--mono); color: #A89C95; }
.sv-get { display: grid; grid-template-columns: repeat(5, 1fr); gap: 0; margin-top: 30px; border-top: 1px solid #3A3431; }
.sv-get a { display: block; padding: 22px 20px 24px 0; border-bottom: 1px solid #3A3431; color: #F1EEEA; text-decoration: none; }
.sv-get b { display: block; font: 400 clamp(22px, 2vw, 30px)/1.2 var(--mono); } .sv-get span { display: block; margin-top: 8px; font: 14px/1.5 var(--mono); color: #A89C95; }
.sv-get i { display: inline-block; margin-top: 16px; padding: 9px 16px; border: 1px solid #FF2A2A; font: normal 15px var(--mono); color: #FF2A2A; }
.sv-get a:hover i, .sv-get a:focus-visible i, .sv-get a.yours i { background: #FF2A2A; color: #0B0A09; }
.sv-sum { overflow-x: auto; } .sv-sum code { font-size: 13px; overflow-wrap: anywhere; } .sv-sum dt { margin-top: 14px; color: #F1EEEA; } .sv-sum dd { margin: 2px 0 0; }
.ab-prose h3 { margin: 26px 0 8px; } .ab-prose ul { padding-left: 20px; } .ab-prose li { margin: 0 0 8px; }
@media (max-width: 1000px) { .sv-get { grid-template-columns: 1fr 1fr; } } @media (max-width: 560px) { .sv-get { grid-template-columns: 1fr; } .sv-get a { padding-right: 0; } }
"""

# marks the download for the computer the page is open on, and helps iPhones, which want a film in pieces
JS = """<script>(function () {
  var u = navigator.userAgent, id = /Windows/.test(u) ? 'win' : /Macintosh/.test(u) && !navigator.maxTouchPoints ? 'mac' : /Android/.test(u) ? 'and' : /Linux/.test(u) ? 'lin' : '', a = id && document.querySelector('.sv-get [data-os=' + id + ']'); if (a) a.classList.add('yours');
  var v = document.querySelector('.sv-film video'), t; if (v) v.addEventListener('play', function () { clearTimeout(t); t = setTimeout(function () { if (v.readyState < 2 && !v.dataset.whole) { v.dataset.whole = 1; fetch('/assets/film/the-network.mp4').then(function (r) { return r.blob(); }).then(function (b) { v.src = URL.createObjectURL(b); v.play(); }); } }, 4000); });
})();</script>
"""


def build(B):
    esc, dm = B.esc, B.dm; D = json.loads((ROOT / 'content' / 'sovnet.json').read_text(encoding='utf-8'))
    get = ''.join(f'<a href="{D["at"]}{f["file"]}" data-os="{f["id"]}"><b>{esc(f["name"])}</b><span>{esc(f["need"])}</span><i>Download, {round(f["bytes"] / 1e6)} MB</i></a>' for f in D['files'])
    sums = ''.join(f'<dt>{f["file"]}</dt><dd><code>{f["sha256"]}</code></dd>' for f in D['files'])
    body = f"""<div class="dk-main">
  <section class="dk-hero">
    <p class="dk-kick">{dm()}Sovnet {D['version']}{dm()}</p>
    <h1 class="dk-h1">Sovnet</h1>
    <p class="dk-lede">A browser for computers and Android phones. It blocks trackers, carries a small library you can read with no connection, and can wipe itself in a second. It’s free, and nobody makes money out of it.</p>
  </section>
  <section class="dk-sec ab-wrap" id="get">
    <div class="sv-get">{get}</div>
    <p style="margin-top:14px">Version {D['version']}, {D['date']}. The files are kept on GitHub, which belongs to Microsoft and sees the address you download from, as any site does.</p>
    <p>There’s also <a href="/sovnet/os/">Sovnet OS</a>, a whole computer on a USB stick with this browser on it. Pull it out and everything you did is gone.</p>
    <figure class="sv-film"><video controls playsinline preload="none" poster="/assets/film/the-network.jpg" src="/assets/film/the-network.mp4" aria-label="The network we were refused, a film"></video><figcaption>The network we were refused. One minute thirty-three, with sound.</figcaption></figure>
  </section>
  <section class="dk-sec ab-wrap"><div class="ab-prose">
    <h2>Opening it the first time</h2>
    <p>Your computer will say it doesn’t know who made this. Microsoft and Apple charge for that, and we haven’t paid them.</p>
    <h3>Windows</h3>
    <p>Unpack the whole zip first, then open the Sovnet folder and double-click Sovnet. If Windows says it protected your PC, press “More info”, then “Run anyway”.</p>
    <h3>Mac</h3>
    <p>Drag Sovnet into Applications and open it. Your Mac will refuse. Press Done, open System Settings, go to Privacy &amp; Security, scroll down and press “Open Anyway” next to the line about Sovnet. You do this once. Nobody has tried the Mac version for us yet, so <a href="https://x.com/Invariance_Tech" rel="noopener">tell us</a> how it goes.</p>
    <h3>Android</h3>
    <p>Open the file you’ve downloaded. Your phone will ask whether this browser or file manager may install apps. Say yes, install Sovnet, then turn that permission off again in Settings.</p>
    <h3>Linux</h3>
    <p>Unpack it and run <code>./sovnet</code>. On Ubuntu 23.10 or later, first run <code>sudo ./allow-on-ubuntu.sh</code> once, so that Chromium can keep each page shut in its own box.</p>

    <h2>What it does</h2>
    <ul>
      <li>It leaves out files from tracking and advertising firms, and a shield next to the address shows what it stopped.</li>
      <li>It muddies the details sites use to recognise your computer, differently for each site.</li>
      <li>It cuts the tracking off links, and asks before opening a page that isn’t encrypted.</li>
      <li>There’s a library inside: 30 books and pamphlets by Marx, Engels, Lenin, Luxemburg and others, nearly two million words. You can search all of it and read it on a train.</li>
      <li>It speaks English, Spanish, Russian and Chinese. We translated the menus ourselves, so tell us what sounds wrong.</li>
      <li>On a computer, you can load the WireGuard file from your VPN, or a Shadowsocks, VLESS, VMess, Trojan or Hysteria 2 link. If the VPN drops, pages stop loading. Sovnet won’t go around it.</li>
      <li>On a computer, it can open a window through Tor, if Tor Browser is running.</li>
      <li>Ctrl+Shift+X clears your logins, cookies and history, and closes it. On a phone it’s in the menu.</li>
    </ul>

    <h2 id="limits">What it can’t do</h2>
    <p>It doesn’t make you anonymous. Without a VPN or Tor, every site sees your address and your provider sees which sites you visit. With a VPN, the VPN company sees them instead.</p>
    <p>Nobody outside has checked it, and it’s young. If you could be arrested for what you read or write, use <a href="https://www.torproject.org/" rel="noopener">Tor Browser</a>. Some countries punish the use of VPNs and Tor, and <a href="/safety/digital/">our guide to digital security</a> says more about that.</p>
    <p>For your bank, use the browser that came with your computer.</p>

    <h2>Keeping it up to date</h2>
    <p>Holes are found in Chromium every few weeks. Sovnet doesn’t update itself. Once a day it asks this site for the newest version number and tells you if yours is old. That question carries nothing about you, but Cloudflare, which hosts this site, sees the address it came from. You can turn it off in Settings. To update, download the new one and throw the old folder away. Your bookmarks and settings are kept somewhere else.</p>

    <h2>On a phone</h2>
    <p>The Android version is new and much smaller. It uses the web engine that’s already on your phone, which Google keeps up to date. It has no VPN or Tor of its own: turn your VPN app on first and Sovnet goes through it like everything else. If you need Tor on a phone, use Tor Browser.</p>
    <p>There’s no Sovnet for the iPhone. Apple only lets apps in through its shop. Onion Browser is listed on <a href="https://www.torproject.org/download/" rel="noopener">the Tor Project’s site</a>.</p>

    <h2>Checking your copy</h2>
    <p>If somebody passed you a copy, make sure it hasn’t been changed. Work out its SHA-256 and compare it with the one below. On Windows, open PowerShell and run <code>Get-FileHash Sovnet-Windows.zip</code>. On a Mac it’s <code>shasum -a 256 Sovnet-Mac.zip</code>, and on Linux <code>sha256sum Sovnet-Linux.tar.xz</code>.</p>
    <dl class="sv-sum">{sums}</dl>

    <h2>What it’s made of</h2>
    <p>Underneath is Chromium, the open part of Google Chrome, in the form the Qt project gives out. The tunnel for VPNs is sing-box. The window, the pages, the blocking and the shield are ours, written in Python, and in Java on Android. You can read all of it in the <code>code</code> folder of your copy, and the licences are in there too.</p>
    <p>Also: <a href="/rooms/">Council rooms</a> · <a href="/safety/photos/">Photo cleaner</a> · <a href="/futures/a-network-without-owners/">A network without owners</a></p>
  </div></section>
</div>"""
    out = B.page('Sovnet · TIA', 'A free browser for Windows, Mac, Linux and Android that blocks trackers, carries a library and can wipe itself. What it does, and what it can’t.',
                 '/sovnet/', body, css=B.ABOUT_CSS + CSS, script=False, active=None, scripts=JS)
    d = ROOT / 'sovnet'; d.mkdir(exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8')
    (d / 'version.json').write_text(json.dumps({'version': D['version'], 'android': D['android'], 'date': D['date'], 'urgent': D['urgent']}) + '\n', encoding='utf-8')
    return 1
