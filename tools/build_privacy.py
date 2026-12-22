"""Two pages: /safety/digital/ (a plain digital security guide) and /futures/a-network-without-owners/ (an essay).
Called from build_archive.py after the other pages are built."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

GUIDE = [
    ('First, who are you hiding from?', '#FF2A2A', [
        'Security is always against someone. A nosy flatmate, your employer, a platform that sells your data, police who take your phone, and a state that watches the network are five different problems with five different answers.',
        'Write down what you need to protect (names of comrades, messages, your location, the fact that you are in a group at all) and who would want it. Then protect that, not everything.',
        'The more powerful the opponent, the less any app can save you. Against a state, habits matter more than tools: say less, keep less, meet in person.',
    ]),
    ('Metadata gives you away', '#FF6B3D', [
        'Who you talk to, when, how often and from where is metadata. It is often more revealing than what you say, and many "encrypted" apps still collect it.',
        'A phone number is an identity. Where SIM cards are registered under real names, any account tied to your number is tied to you.',
        'Photos carry the place and time they were taken. Strip it before you share them: our photo cleaner does this in your browser, at /safety/photos/.',
        'A group chat is a membership list. Keep groups small and delete them when the work is done.',
    ]),
    ('Messaging', '#F2C14E', [
        'Signal: end-to-end encrypted and open source, with disappearing messages. It needs a phone number to sign up, though you can hide it behind a username. It is blocked in some countries, including China.',
        'SimpleX Chat: no phone number, no username, no user ID of any kind. Each contact gets its own separate address.',
        'Briar: messages go straight from phone to phone, over Tor when there is internet and over Bluetooth or Wi-Fi when there is not. Android only.',
        'Cwtch: messaging and groups over Tor, built to hide who talks to whom.',
        'WeChat, Telegram groups, Instagram and ordinary SMS are not end-to-end encrypted by default. Assume the company, and anyone it answers to, can read them.',
    ]),
    ('Your phone and computer', '#34CFB0', [
        'Use a long passcode, not a four-digit PIN. Modern iPhones and Android phones encrypt everything once a passcode is set.',
        'In many places police can force a fingerprint or face unlock more easily than a passcode. Before a protest or a border, turn biometrics off.',
        'Install updates as soon as they come. Most break-ins use holes that were already fixed.',
        'Turn on disappearing messages. What does not exist cannot be seized.',
        'A cheap second phone for organising keeps your everyday life and your political life apart.',
    ]),
    ('Browsing and reading', '#4DA3FF', [
        'Tor Browser hides what you read from your network and hides who you are from the sites you visit. It is slower, and some networks block it; bridges help.',
        'A VPN does not make you anonymous. It moves your trust from your internet provider to the VPN company.',
        'Tails is a whole system that runs from a USB stick, sends everything through Tor and forgets everything when you shut it down.',
        'This site works offline: install it from /app/, or share a text phone to phone from /share/. A printed copy cannot be logged.',
    ]),
    ('If a device is taken', '#B48CFF', [
        'Do not unlock it, and do not answer questions without a lawyer where you have that right.',
        'Tell the people in your contacts that it was taken, so they can leave groups and change what they need to.',
        'Keep an encrypted backup somewhere else, so losing a phone does not mean losing your work.',
    ]),
    ('Where the law is against you', '#FF4FA3', [
        'In some countries the tools on this page are themselves illegal or watched. In China, using a VPN or Tor without approval breaks the law, all SIM cards and many accounts are registered under real names, and using a blocked app can itself draw attention.',
        'There, the safest choices are usually the oldest: talk in person, write less down, and keep the circle of people who know small.',
        'This is general guidance, not legal advice. Know the law where you are and weigh the risk honestly.',
    ]),
]

ESSAY = [
    ('A network without owners', None, [
        'WhatsApp can’t read your group’s messages. It does know who is in the group, who set it up, what their phone numbers are and when each of them was last online. If you organise there, Meta has your membership list, and a court can get it from them.',
        'Most of us have accepted this as the price of being reachable. A few companies own the computers we talk through, so they set the rules. They can close an account with ten years of someone’s life in it and never have to explain why.',
    ]),
    ('The landlord comes back', None, [
        'So people build alternatives, and some of them end up selling plots. You get your own little server, which is a good idea. Then you find out that names on the network are limited, that somebody bought most of them early on, and that you’ll be buying yours from him. It’s all written to a public ledger, forever.',
        'We don’t see how that is meant to be freedom. A name you paid for, that never changes and that anyone can look up, is about the easiest thing in the world to trace back to you. And since hardly anyone wants a server humming in the hall cupboard, people rent one from a hosting company, which can pull the plug whenever it likes. We’ve been here before.',
    ]),
    ('What we’d do with it', None, [
        'The personal server is worth keeping. You should be able to run one at home, or share one with your building or your union branch, and pack up and move it if you fall out with whoever hosts it.',
        'Names should cost nothing, and you should have as many as you want. If a group needs to know that somebody is who they say they are, the group can vouch for them.',
        'Then there’s the question of who talks to whom, which the police often care about more than what was said. Tor has been hiding that since the early 2000s by bouncing traffic between volunteers. Cwtch does it for group chat. It’s slower and a bit clumsy, but it works, and with public money behind it, it would work a lot better.',
        'The machines themselves are the hard part, because data centres cost a fortune and eat electricity. We’d run them the way a decent town runs its waterworks: publicly owned, with the people who work there and the people who depend on it deciding what happens.',
    ]),
    ('Whose internet was it?', None, [
        'The American state paid for the early internet, through the military and then through the National Science Foundation, whose network was the backbone until 1995. Then it was given to private companies, and we’ve been paying them for access ever since.',
        'No app is going to undo that, ours included. Somebody has to take back the cables and the buildings. In the meantime use what there is, and be careful who you let in.',
    ]),
]


def build(B):
    esc, page, dm = B.esc, B.page, B.dm
    secs = ''.join(f'<section class="sg-s" style="--c: {c}"><h2>{esc(h)}</h2><ul>{"".join(f"<li>{esc(x)}</li>" for x in items)}</ul></section>' for h, c, items in GUIDE)
    css = B.ABOUT_CSS + """
.sg { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 18px; }
.sg-s { padding: 20px 22px; border: 1px solid #262626; border-top: 4px solid var(--c); background: #0D0D0D; }
.sg-s h2 { margin: 0 0 10px; font-size: 22px; color: #FFFFFF; }
.sg-s ul { margin: 0; padding-left: 18px; display: grid; gap: 8px; }
.sg-s li { font-family: var(--serif); font-size: 16px; line-height: 1.55; color: #EDE6DC; }
@media print { .dk-head, .dk-foot, .rd-mini, .tia-follow { display: none !important; } body, .sg-s { background: #FFFFFF !important; color: #000000 !important; } .sg-s * { color: #000000 !important; } }
"""
    body = f"""<div class="dk-main">
  <section class="dk-hero">
    <p class="dk-kick">{dm()}Digital security{dm()}</p>
    <h1 class="dk-h1">Keeping your group safe online</h1>
    <p class="dk-lede">Who to hide from, what gives you away, and which tools fit which danger. Plain guidance drawn from the EFF's Surveillance Self-Defense and the projects named below. It is not legal advice, and in some countries the tools themselves are the risk.</p>
  </section>
  <div class="ab-wrap sg">{secs}</div>
  <section class="dk-sec ab-wrap"><div class="ab-prose">
    <h2>Read more</h2>
    <p><a href="https://ssd.eff.org/" target="_blank" rel="noopener">Surveillance Self-Defense ↗</a>, EFF: guides for every device and situation. <a href="https://www.torproject.org/" target="_blank" rel="noopener">Tor Project ↗</a> · <a href="https://simplex.chat/" target="_blank" rel="noopener">SimpleX ↗</a> · <a href="https://briarproject.org/" target="_blank" rel="noopener">Briar ↗</a> · <a href="https://cwtch.im/" target="_blank" rel="noopener">Cwtch ↗</a> · <a href="https://tails.net/" target="_blank" rel="noopener">Tails ↗</a></p>
    <p>Also: <a href="/safety/">Going to a protest</a> · <a href="/safety/photos/">Photo cleaner</a> · <a href="/rooms/">Council rooms</a> · <a href="/futures/a-network-without-owners/">A network without owners</a></p>
  </div></section>
</div>"""
    out = page('Digital security · TIA', 'Keeping your group safe online: threat models, metadata, messaging, devices, browsing, and where the law is against you.',
               '/safety/digital/', body, css=css, script=False, active=None)
    d = ROOT / 'safety' / 'digital'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8')

    prose = ''.join(f'<h2>{esc(h)}</h2>' + ''.join(f'<p>{esc(p)}</p>' for p in ps) for h, _, ps in ESSAY[1:])
    body = f"""<div class="dk-main">
  <section class="dk-hero">
    <p class="dk-kick">{dm('#7FE3FF')}Futures · Essay{dm('#7FE3FF')}</p>
    <h1 class="dk-h1">{esc(ESSAY[0][0])}</h1>
    <p class="dk-lede">{esc(ESSAY[0][2][0])}</p>
  </section>
  <section class="dk-sec ab-wrap"><div class="ab-prose">
    <p>{esc(ESSAY[0][2][1])}</p>
    {prose}
    <p>We’ve made a start: <a href="/rooms/">Council rooms</a>, an encrypted group chat where the members vote on everything.</p>
    <p>Next: <a href="/safety/digital/">Keeping your group safe online</a> · <a href="/futures/">All futures</a></p>
  </div></section>
</div>"""
    out = page('A network without owners · TIA Futures', 'WhatsApp can’t read your messages, but it has your membership list. On who owns the network we talk through, and who should.',
               '/futures/a-network-without-owners/', body, css=B.ABOUT_CSS, script=False, active=None)
    d = ROOT / 'futures' / 'a-network-without-owners'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8')
    return 2


def build_drift(B):
    """/drift/: the plates printed live five ways, with sentences from the archive. Aesthetic first."""
    import json
    plates = sorted(x.stem for x in (ROOT / 'assets' / 'plates').glob('*.webp'))
    css = B.ABOUT_CSS + """
#dft { position: relative; height: calc(100vh - 40px); min-height: 520px; background: #000000; overflow: hidden; }
#dft canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
#dft-cap { position: absolute; left: clamp(20px, 5vw, 64px); bottom: clamp(24px, 7vh, 72px); max-width: min(760px, 82vw); text-decoration: none; opacity: 0; transform: translateY(10px); transition: opacity 0.9s, transform 0.9s; }
#dft-cap.on { opacity: 1; transform: none; }
#dft-q { display: block; font: 400 clamp(22px, 2.6vw, 38px)/1.28 var(--serif); color: #FFFFFF; text-shadow: 0 2px 24px rgba(0,0,0,0.85); }
#dft-src { display: block; margin-top: 12px; font: 13px var(--mono); letter-spacing: 0.08em; color: #FF6B5E; text-shadow: 0 1px 10px #000; }
#dft-cap:hover #dft-q { text-decoration: underline; text-decoration-color: #FF2A2A; text-underline-offset: 6px; }
.dft-top { position: absolute; top: 18px; left: clamp(20px, 5vw, 64px); right: 18px; display: flex; justify-content: space-between; align-items: center; font: 12px var(--mono); letter-spacing: 0.14em; color: #F1EEEA; text-shadow: 0 1px 8px #000; }
.dft-top button { padding: 7px 12px; border: 1px solid rgba(255,255,255,0.35); background: rgba(0,0,0,0.35); color: #FFFFFF; font: 12px var(--mono); cursor: pointer; }
#dft-hint { position: absolute; right: 18px; bottom: 16px; font: 11px var(--mono); color: rgba(255,255,255,0.55); }
#dft-load { position: absolute; inset: 0; display: grid; place-items: center; font: 13px var(--mono); color: #A89C95; }
html.dft-ready #dft-load { display: none; } html.dft-paused #dft-hint::after { content: "  ·  PAUSED"; color: #FF2A2A; }
html.dft-nogl #dft-load::after { content: " (this needs WebGL)"; }
@media (max-width: 700px) { #dft { height: calc(100svh - 60px); } #dft-hint { display: none; } }
"""
    body = f"""<div class="dk-main" style="padding: 0; max-width: none">
  <div id="dft" aria-label="Drift: the plates, printed live, with sentences from the archive">
    <canvas id="dft-cv"></canvas><div id="dft-load">Loading the plates…</div>
    <div class="dft-top"><span>TIA · DRIFT · <span id="dft-n"></span></span><button type="button" id="dft-fs">Full screen</button></div>
    <a id="dft-cap" href="/archive/"><span id="dft-q"></span><span id="dft-src"></span></a>
    <p id="dft-hint">Space pauses · ← → skip · click a sentence to read it</p>
  </div>
</div>"""
    out = B.page('Drift · TIA', 'The plates of the archive, printed live five ways, with a sentence from the classics on each. Leave it running.',
                 '/drift/', body, css=css, script=False, active=None,
                 scripts=f'<script>window.DFT_PLATES={json.dumps(plates)};</script>\n<script src="/assets/drift.js?v={B._v("assets/drift.js")}" defer></script>')
    d = ROOT / 'drift'; d.mkdir(exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8')


def build_prints(B):
    """/archive/fingerprints/: every text in the galaxy as a flower of its paragraphs."""
    css = B.ABOUT_CSS + """
.fp-hero { position: relative; display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.1fr); gap: 24px; align-items: center; min-height: min(78vh, 760px); }
@media (max-width: 860px) { .fp-hero { grid-template-columns: 1fr; } }
#fp-hero { width: 100%; aspect-ratio: 1; max-height: 78vh; display: block; }
#fp-hero-t { display: block; text-align: center; font: 12px var(--mono); letter-spacing: 0.1em; color: #A89C95; margin-top: -8px; }
#fp-count { font: 13px var(--mono); color: #FF6B5E; }
#fp-legend { display: flex; flex-wrap: wrap; gap: 6px 14px; margin: 18px 0 22px; font: 11px var(--mono); color: #CFC6BD; }
#fp-legend i { display: inline-block; width: 10px; height: 10px; margin-right: 6px; vertical-align: -1px; }
#fp-wall { display: block; width: 100%; background: #000; }
#fp-tip { position: fixed; z-index: 50; max-width: 280px; padding: 10px 12px; border: 1px solid #3A3A3A; background: rgba(8,8,8,0.94); pointer-events: none; }
#fp-tip b { display: block; font: 600 15px var(--serif); color: #FFF; } #fp-tip span { display: block; font: 11px var(--mono); color: #A89C95; margin: 3px 0 6px; } #fp-tip em { font: italic 13px var(--serif); color: #EDE6DC; }
"""
    body = f"""<div class="dk-main">
  <section class="fp-hero ab-wrap">
    <div>
      <p class="dk-kick">{B.dm()}Archive · Fingerprints{B.dm()}</p>
      <h1 class="dk-h1" style="font-size: clamp(40px, 5.2vw, 76px)">Every book, as a flower</h1>
      <p class="dk-lede">Each petal is one paragraph, placed round the circle in reading order. Its colour is what the paragraph is about; its length is how far it strays from the book's own centre of meaning. A treatise that keeps to one subject blooms in one colour. A book of letters bursts.</p>
      <p id="fp-count">Loading…</p>
    </div>
    <div><canvas id="fp-hero" aria-label="Capital, Volume I as a flower of its paragraphs"></canvas><span id="fp-hero-t"></span></div>
  </section>
  <section class="dk-sec ab-wrap">
    <div id="fp-legend"></div>
    <canvas id="fp-wall" aria-label="Every text in the archive as a flower of its paragraphs. Click one to read it."></canvas>
    <div id="fp-tip" hidden></div>
    <div class="ab-prose"><p>Built from the same 30,000 paragraphs as <a href="/archive/galaxy/">the galaxy of texts</a>: the subjects are its 22 clusters, and the distances are measured in its map of meaning. Click any flower to read the book.</p></div>
  </section>
</div>"""
    out = B.page('Fingerprints · TIA', 'Every book in the archive drawn as a flower of its paragraphs: colour for subject, length for how far each strays from the book\'s centre.',
                 '/archive/fingerprints/', body, css=css, script=False, active='Archive',
                 scripts=f'<script src="/assets/prints.js?v={B._v("assets/prints.js")}" defer></script>')
    d = ROOT / 'archive' / 'fingerprints'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8')
