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
    ('Your name', 'Usually your phone number, the same one everywhere', 'Whatever you type. It’s free, and each room gets its own'),
    ('In charge', 'The admin, and the company above them', 'More than half of the members'),
    ('Bad admins', 'You put up with them or start a new group', 'Delegates can be voted out at any time'),
    ('Server', 'The company’s', 'Ours, or any the room votes for'),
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
    <p class="dk-lede">A Council room is a group chat that nobody owns. It’s encrypted, you don’t need an account, and anything that changes the room goes to a vote.</p>
    <p class="cr-go"><a href="/rooms/">Open a room</a><a href="#limits">What it can’t do</a></p>
  </section>
  <section class="dk-sec ab-wrap"><div class="ab-prose">
    <h2>Who runs it</h2>
    <p>Everybody in it. Most group chats belong to whoever pressed “new group”: they can throw you out, let their friends in or wipe the lot, and above them sits a company that can do the same to them. Open a room here and you get one vote, like the person who joined five minutes ago.</p>
    <p>If you want to let someone in, or get rid of them, you propose it and people vote. The same goes for renaming the room, setting messages to vanish, or shutting the whole thing down. You need more than half of all the members, including the ones who are asleep, so in a room of twenty that’s eleven people. If the vote is about removing you, you don’t get one.</p>
    <p>Voting on every single newcomer gets old fast. So a room can pick a delegate, who is allowed to let people in and has no other powers. If they start letting in the wrong people, a majority can sack them on the spot. We took that from the Paris Commune, whose delegates could be recalled at any time. Marx singled that out for praise.</p>
    <p>Could someone hack their copy and kick people out anyway? They can try. Every other phone and laptop in the room does its own count, sees there was no vote, and ignores them.</p>

    <h2>Votes, jobs and polls</h2>
    <p>Votes settle things. A poll only finds something out, usually which evening most people can come, and everybody ticks whatever suits them. The jobs list is what it sounds like: anyone can add one, and you put your own name to it. You can’t put somebody else’s.</p>
    <p>“Agree” under a message shows your name to the whole room, the same as saying it. For a vote where nobody can see who voted for what, use the <a href="/ballot/">Secret ballot</a>.</p>
    <p>You can send voice notes of up to two minutes. They’re encrypted like everything else, but a voice is easier to recognise than typing, so think about who might one day hold somebody’s phone.</p>

    <h2>What the server sees</h2>
    <p>You won’t all be online at the same moment, so a server has to hold messages until people pick them up. We call it the relay. What it holds is scrambled and filed under a random address, and it’s padded out so that a short message and a vote look alike. After 30 days it’s deleted.</p>
    <p>The relay does see your IP address and the time you connect, and there’s no way round that. Your internet provider sees it too, and so does Cloudflare, because our relay runs on their network. Somebody who watched it for long enough could work out which addresses share a room. If you can use Tor safely where you live, Tor Browser hides your address.</p>

    <h2>The encryption</h2>
    <p>It’s called Messaging Layer Security. The Internet Engineering Task Force published it as an open standard, RFC 9420, and it was made for groups. The keys change each time somebody joins or leaves, which is why new people can’t scroll back through old messages and people who’ve been removed can’t read new ones.</p>
    <p>For the key exchange we use X25519 together with ML-KEM-768. That second one is there because of quantum computers: someone could record your traffic today and hope to crack it in fifteen years.</p>
    <p>None of the cryptography is ours. It comes from a library called ts-mls, which uses hpke-js and noble-curves. <strong>Nobody has formally audited that library, or the code we wrote around it.</strong></p>
    <p>You’ll find eight words next to every name on the People tab, and eight more for the room. Ring each other up and read them out. If they match, nobody has got in between you.</p>

    <h2>Next to an ordinary group chat</h2>
    <p>We made the longer argument in <a href="/futures/a-network-without-owners/">A network without owners</a>.</p>
    <table class="cr-t"><thead><tr><td></td><th scope="col">Ordinary group chat</th><th scope="col">Council rooms</th></tr></thead><tbody>{rows}</tbody></table>

    <h2 id="limits">What it can’t do</h2>
    <p>The big one first: anyone watching your connection can tell you’re using it, even though they can’t read a word. In some countries that alone will get you noticed. You know your own situation better than we do, so think about that before you open a room, and find out what the law says.</p>
    <p>Nothing here stops a member from taking a screenshot or repeating what they read. When a message vanishes or gets withdrawn, that works because the other people’s apps cooperate and delete it.</p>
    <p>If the police have your phone and it’s unlocked, they have your rooms. Lock the phone. You can also set a passphrase for the rooms, under “This device” on the front page, but write it down somewhere safe, since we have no way of getting it back for you.</p>
    <p>You’re also trusting this website. Your browser downloads the program from us each time, and if somebody broke in here, or forced our hand, they could swap it for a bad one. That’s what the downloadable copy below is for.</p>
    <p>And it’s new. People have been picking Signal apart for more than ten years, and nobody has done that to this. If you can use Signal and you don’t mind giving it a phone number, use Signal for the dangerous stuff. For the really dangerous stuff, go for a walk together and leave the phones at home.</p>

    <h2>Keep your own copy</h2>
    <p>The whole thing is one file, {one['size'] // 1024} KB. Save it, open it in a browser and it works the same, except that the program no longer comes from us. Put it on a USB stick and pass it round.</p>
    <p><a href="/assets/rooms/council-rooms.html" download="council-rooms.html">Download council-rooms.html</a></p>
    <p>To make sure nobody has tampered with it, check its SHA-256, which should be <code>{one['sha256']}</code>. Run <code>shasum -a 256 council-rooms.html</code> on a Mac or Linux, or <code>certutil -hashfile council-rooms.html SHA256</code> on Windows. Better still, compare yours with one a friend downloaded somewhere else.</p>

    <h2>Run your own relay</h2>
    <p>You don’t have to use ours. An old laptop or the cheapest server you can rent will do, and the room can vote to move there. Just do it while the old relay is still up, because the vote has to go through it. If a relay dies on you, everyone keeps the messages they’ve already got, but you’ll need to start a new room.</p>
    <p>You need Node 22.13 or newer and this file: <a href="/assets/rooms/relay.mjs" download="relay.mjs">relay.mjs</a> ({rel['size'] // 1024} KB, SHA-256 <code>{rel['sha256']}</code>).</p>
    <pre>node relay.mjs</pre>
    <p>It runs on port 8790 and saves to a folder called relay-data (set <code>PORT</code> or <code>DATA</code> if you want something else). Browsers will only talk to it over https, so you’ll need a web server in front. In Caddy:</p>
    <pre>relay.example.org {{
    reverse_proxy localhost:8790
}}</pre>
    <p>Then propose the new address in the Room tab.</p>

    <h2>Small print</h2>
    <p>Fifty people is the limit. Your phone and your laptop count as two members, so if you want both, both have to be let in. If a device is offline for more than 30 days it can’t catch up and will have to ask to join again. We shrink pictures and strip out the location, camera and time before they’re sent. There’s no visitor counter on the rooms page.</p>
    <p>Also: <a href="/safety/digital/">Digital security</a> · <a href="/safety/photos/">Photo cleaner</a> · <a href="/circle/">Study circles</a></p>
  </div></section>
</div>"""
    out = B.page('How Council rooms work · TIA', 'Encrypted group chat that nobody owns. How the voting works, what our server can see, and when you should use Signal instead.',
                 '/rooms/how/', body, css=B.ABOUT_CSS + CSS, script=False, active=None)
    d = ROOT / 'rooms' / 'how'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8')
