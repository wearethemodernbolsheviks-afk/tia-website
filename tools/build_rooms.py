"""/rooms/how/: how Council rooms work, and what they cannot do. The app at /rooms/ is built by tools/rooms/build.mjs."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CSS = """
.cr-t { width: 100%; border-collapse: collapse; margin: 18px 0 26px; font-family: var(--serif); font-size: 17px; line-height: 1.45; }
.cr-t th, .cr-t td { padding: 12px 14px 12px 0; border-bottom: 1px solid #2C2C2C; text-align: left; vertical-align: top; }
.cr-t th { font-weight: 400; color: #A89C95; } .cr-t thead th { font-family: var(--mono); font-size: 13px; } .cr-t td:last-child { color: #FFFFFF; }
.cr-go { display: flex; flex-wrap: wrap; gap: 12px; margin: 24px 0 0; }
.cr-go a { padding: 12px 20px; border: 1px solid #FF2A2A; color: #FFFFFF; font: 15px var(--mono); text-decoration: none; } .cr-go a:first-child { background: #FF2A2A; color: #000000; } .cr-go a:hover { text-decoration: underline; }
.ab-prose pre { overflow-x: auto; padding: 14px 16px; border: 1px solid #2C2C2C; background: #0B0B0B; color: #EDE6DC; font: 14px/1.6 ui-monospace, Menlo, Consolas, monospace; white-space: pre; }
.ab-prose code { font: 0.86em ui-monospace, Menlo, Consolas, monospace; overflow-wrap: anywhere; }
@media (max-width: 640px) { .cr-t, .cr-t tbody, .cr-t tr, .cr-t td, .cr-t th { display: block; } .cr-t thead { display: none; } .cr-t tr { padding: 12px 0; border-bottom: 1px solid #2C2C2C; } .cr-t td, .cr-t th { padding: 2px 0; border: 0; } .cr-t td::before { content: attr(data-h) ": "; color: #A89C95; } }
"""

ROWS = [
    ('Your name', 'An account, often tied to your phone number and the same everywhere', 'Made on your device, free, a new one for every room, and thrown away with it'),
    ('Who is above you', 'The admin, and the company above the admin', 'Nobody'),
    ('Who decides', 'Whoever made the group, and whoever they appoint', 'A majority of everyone in the room'),
    ('Who can be recalled', 'Not the person who made the group', 'Every delegate, at any time'),
    ('Whose server', 'The company’s, and there is no other', 'Any relay the room votes for, including your own'),
]


def build(B):
    esc, dm = B.esc, B.dm
    sums = json.loads((ROOT / 'assets' / 'rooms' / 'sums.json').read_text(encoding='utf-8'))
    one, rel = sums['council-rooms.html'], sums['relay.mjs']
    rows = ''.join(f'<tr><th scope="row">{esc(a)}</th><td data-h="Ordinary group chat">{esc(b)}</td><td data-h="Council rooms">{esc(c)}</td></tr>' for a, b, c in ROWS)
    body = f"""<div class="dk-main">
  <section class="dk-hero">
    <p class="dk-kick">{dm()}Council rooms{dm()}</p>
    <h1 class="dk-h1">How the rooms work</h1>
    <p class="dk-lede">A Council room is a private group chat with no owner. Messages are sealed on your device and opened on the devices of the people in the room. Who comes in, who is put out and what the rules are is up to the room.</p>
    <p class="cr-go"><a href="/rooms/">Open a room</a><a href="#limits">What it cannot do</a></p>
  </section>
  <section class="dk-sec ab-wrap"><div class="ab-prose">
    <h2>Who runs it</h2>
    <p>The room does. In most group chats somebody made the group, and that person, or the company, holds the power to add, expel and delete. Here whoever opens the room has one vote, the same as whoever came in last.</p>
    <p>Letting someone in, removing someone, renaming the room, making messages vanish, moving to another server and closing for good are all proposals. A proposal carries when more than half of everybody in the room is for it. Staying away counts for nothing, so three people cannot run a room of twenty by turning up late. The person whose removal is proposed does not vote on it.</p>
    <p>Voting on every newcomer gets tiresome, so a room can make somebody a delegate. A delegate may open the door and nothing else, and a majority can recall them at any moment. Marx praised the Paris Commune for that rule: its delegates were elected, bound by the instructions of those who sent them, and could be recalled at any time.</p>
    <p>Votes are checked by every device separately. If somebody alters their copy of the program to expel a person without a vote, the other devices see that no vote was carried and throw the change away.</p>

    <h2>What the relay knows</h2>
    <p>People are not all online at once, so something has to hold the parcels until they are collected. That is the relay. It has no accounts and no list of rooms or members. It holds sealed blobs under a random address, padded to a few standard sizes, and deletes them after 30 days. It cannot open them, and it cannot tell a message from a vote.</p>
    <p>It does see the internet address each device connects from, and when. So does your network. Our relay runs on Cloudflare, so Cloudflare sees it too. Somebody who can watch a relay for long enough could work out which addresses use the same room. Tor Browser hides yours, where Tor is available and safe to use.</p>

    <h2>The encryption</h2>
    <p>Rooms use Messaging Layer Security, an open standard for encrypted groups published by the Internet Engineering Task Force as RFC 9420. Keys change whenever somebody comes or goes. A newcomer cannot read what was said before they came in, and a person who was removed cannot read what is said after.</p>
    <p>The key exchange combines two methods, X25519 and ML-KEM-768. The second was designed to hold against quantum computers, for the case where somebody records traffic now to break it later.</p>
    <p>We did not invent any cryptography. We use an existing library, ts-mls, together with hpke-js and noble-curves. <strong>That library has had no formal security audit, and neither has our code on top of it.</strong></p>
    <p>Each person has eight words that belong to their keys, and the room as a whole has eight more. Read them to each other in person or by voice. If they match, nobody is sitting in between.</p>

    <h2>Next to an ordinary group chat</h2>
    <p>We argued for something like this in <a href="/futures/a-network-without-owners/">A network without owners</a>. The usual group chat on a company’s app looks like this beside it.</p>
    <table class="cr-t"><thead><tr><td></td><th scope="col">Ordinary group chat</th><th scope="col">Council rooms</th></tr></thead><tbody>{rows}</tbody></table>

    <h2 id="limits">What it cannot do</h2>
    <p><strong>It does not hide that you are using it.</strong> Where the state watches the network, using an unusual encrypted service can draw attention by itself, whatever you say on it. Know the law where you live.</p>
    <p><strong>It cannot stop a member from talking.</strong> Anybody in the room can copy what they read or photograph the screen. Vanishing and withdrawn messages are deleted by the honest devices, and that is all.</p>
    <p><strong>It cannot protect a device that has been taken or broken into.</strong> Set a passphrase under “This device” on the front page, and lock the device itself. A forgotten passphrase cannot be recovered.</p>
    <p><strong>You have to trust the page.</strong> The program is fetched from this site when you open it. If this site were broken into, or forced to, it could serve you a poisoned one. The downloaded copy below avoids that, once you have checked it.</p>
    <p><strong>It has no history to lean on.</strong> Signal has had years of outside scrutiny and this has had none. If a phone number is not a problem for you and Signal works where you live, use Signal for anything dangerous. If your safety depends on a conversation, have it in person.</p>

    <h2>Keep your own copy</h2>
    <p>The whole program fits in one file of {one['size'] // 1024} KB. Save it, open it in a browser from your disk or a USB stick, and it works the same way without fetching any code. Pass it on to whoever needs it.</p>
    <p><a href="/assets/rooms/council-rooms.html" download="council-rooms.html">Download council-rooms.html</a></p>
    <p>Its SHA-256 fingerprint is <code>{one['sha256']}</code>. Check it with <code>shasum -a 256 council-rooms.html</code> on a Mac or Linux, or <code>certutil -hashfile council-rooms.html SHA256</code> on Windows. Compare it with the one a friend got, on another network.</p>

    <h2>Run your own relay</h2>
    <p>A room is not tied to us. Any group can run a relay on an old laptop or a cheap server, and a room can vote to move to it. Move while the old relay still works, because the vote travels through it. If a relay disappears without warning, everybody keeps what they already have, and you open a new room somewhere else.</p>
    <p>It is a single file with nothing to install besides Node 22.13 or newer: <a href="/assets/rooms/relay.mjs" download="relay.mjs">relay.mjs</a> ({rel['size'] // 1024} KB, SHA-256 <code>{rel['sha256']}</code>).</p>
    <pre>node relay.mjs</pre>
    <p>It listens on port 8790 and keeps its parcels in a folder called relay-data. Set <code>PORT</code> and <code>DATA</code> to change either. Browsers insist on https, so put a web server in front of it. With Caddy that is three lines:</p>
    <pre>relay.example.org {{
    reverse_proxy localhost:8790
}}</pre>
    <p>Then open the room, go to the Room tab and propose the new address.</p>

    <h2>Small print</h2>
    <p>A room holds up to fifty people. Each device is its own member, so to use a phone and a laptop, let both in. A device that stays away for more than 30 days loses the thread and has to knock again. Pictures are shrunk and stripped of location, camera and time before they are sent. The page itself has no visitor counter on it.</p>
    <p>Also: <a href="/safety/digital/">Digital security</a> · <a href="/safety/photos/">Photo cleaner</a> · <a href="/circle/">Study circles</a></p>
  </div></section>
</div>"""
    out = B.page('How Council rooms work · TIA', 'Private group rooms with no owner and no accounts: who decides, what the relay can see, how the encryption works, and what it cannot do.',
                 '/rooms/how/', body, css=B.ABOUT_CSS + CSS, script=False, active=None)
    d = ROOT / 'rooms' / 'how'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8')
