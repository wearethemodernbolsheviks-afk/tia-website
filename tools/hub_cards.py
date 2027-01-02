"""The cards on Apps, Capital, Build and Act: one for each thing, the biggest first, and small tools gathered into the one they belong to.
Each card has a moving picture of its own (assets/cards.js draws it, by the name in `art`). build_look.hub puts the page together.
The colours are in assets/cards.css, a line for each. (id, art, title, address, words, [(a way in, its address, a note, the picture it brings up)])"""
import html
import json
from pathlib import Path
from urllib.parse import quote

esc = html.escape
_L = Path(__file__).resolve().parents[1] / 'librarian' / 'data'          # how much there is, from the index itself
NW = len(json.loads((_L / 'works.json').read_text(encoding='utf-8'))); NP = json.loads((_L / 'meta.json').read_text(encoding='utf-8'))['n']
Q = lambda q: ('/librarian/#ask=' + quote(q))
CARDS = {
    'talk': [
        ('tia', '', 'TIA', '/app/', 'This whole site as an app on your phone. Save a text and you can read it with no signal.', [
            ('Get the app', '/app/', 'free'), ('Your saved texts', '/app/#saved', 'no signal needed'), ('Manifesto of the Communist Party', '/archive/marx/communist-manifesto/', '50 min'), ('Every text, by date', '/archive/all/', str(NW)),
            ('The atlas', '/atlas/', '149 events'), ('Films', '/dispatches/#video', 'ours')]),
        ('pluribus', 'threads', 'Pluribus', '/librarian/', 'It answers from the texts and links to the paragraph, and you can argue with it.', [
            (q, Q(q), '') for q in ('Why do I hate my job?', 'Will AI take my job?', 'Why am I always broke?', 'What is the state?')]),
        ('mass', 'planet', 'Mass', '/mass/', 'A public board. Votes move a post up or down, both numbers are there to see, and whatever a moderator does goes on record.', [
            ('Rising', '/mass/?sort=top', 'most up, fewest down'), ('Argued over', '/mass/?sort=split', 'half and half'), ('New', '/mass/?sort=new', 'just posted'), ('Sunk', '/mass/?sort=sunk', 'voted down')]),
        ('rooms', 'seats', 'Council rooms', '/rooms/', 'Group chat that nobody owns. It’s encrypted, you don’t need an account, and the members vote on everything.', [
            ('Open a room', '/rooms/', 'private'), ('Hold a secret ballot', '/ballot/', 'anybody can check the count'), ('Votes, jobs and polls', '/rooms/how/#votes-jobs-and-polls', ''), ('What the server sees', '/rooms/how/#what-the-server-sees', ''), ('What it can’t do', '/rooms/how/#limits', ''), ('Run your own relay', '/rooms/how/#run-your-own-relay', '')]),
        ('sovnet', 'wipe', 'Sovnet', '/sovnet/', 'A browser that blocks trackers and can wipe itself in a second. Or a whole computer on a USB stick: pull it out and everything you did is gone.', [
            ('For Windows', '/sovnet/#windows', 'browser'), ('For Mac', '/sovnet/#mac', 'browser'), ('For Linux', '/sovnet/#linux', 'browser'), ('For Android', '/sovnet/#android', 'browser'), ('The USB computer', '/sovnet/os/', 'any ordinary PC'), ('Putting it on a stick', '/sovnet/os/#putting-it-on-a-stick', 'guide')]),
        ('samizdat', '', 'Samizdat', '/samizdat/', 'Tools for getting a text or a picture out of here and into somebody’s hands.', 0),
    ],
    'samizdat': [('samizdat', '', 'Samizdat', '', 'In the Soviet Union people typed banned books out at home with carbon paper and handed the copies on. These are for doing it now.', 0)],
    'analyse': [
        ('motion', 'circuit', 'Capital in motion', '/capital/', 'Volumes one and two in pictures you can move. This one’s money going round and coming back bigger, and the pink is the part nobody got paid for.', [
            ('The commodity', '/capital/the-commodity/', 'chapter 1'), ('The trick', '/capital/the-trick/', 'chapters 4 to 9'), ('The working day', '/capital/the-working-day/', 'chapter 10'), ('Machinery', '/capital/machinery/', 'chapter 15'), ('The reserve army', '/capital/the-reserve-army/', 'chapter 25'), ('Round and round', '/capital/round-and-round/', 'volume two'), ('All of it', '/capital/', '54 chapters')]),
        ('models', 'clock', 'Models', '/models/', 'The theory, running. Change the numbers, or put your own in and see how much of your day goes unpaid.', [
            ('The working day', '/models/working-day/', 'volume I'), ('The reproduction schemes', '/models/reproduction/', 'volume II'), ('The falling rate of profit', '/models/profit-rate/', 'volume III'), ('Booms and slumps', '/models/goodwin/', 'US, since 1950'), ('Put your own job in', '/spectre/capital/', 'your hours')]),
        ('profits', 'profits', 'Map of capital', '/spectre/capital/', 'Each disc is one of 500 big US companies, the ones in the S&P 500, as big as its profit. The ten in white took more than a third of the lot.', [
            ('Say where you work', '/spectre/capital/', '500 companies'), ('From their accounts', '/spectre/capital/#own', 'any company'), ('A price, in hours', '/spectre/capital/#price', '26 countries'), ('How concentrated is it?', '/spectre/capital/files/#how-concentrated-is-it', ''), ('Where the profit sits', '/spectre/capital/files/#where-the-profit-sits', 'by industry'), ('The fifteen biggest earners', '/spectre/capital/files/#the-fifteen-biggest-earners', ''), ('Where the profit is booked', '/spectre/capital/files/#where-the-profit-is-booked', '')]),
        ('strikes', 'strikes', 'Strikes', '/spectre/strikes/', 'Everybody who walked out, from 1969 to now.', [
            ('Play the map', '/spectre/strikes/', '2 minutes'), ('How long could you last?', '/spectre/strikes/#fund', 'strike fund'), ('Waves, country by country', '/spectre/strikes/figures/#waves-country-by-country', ''), ('How states answer', '/spectre/strikes/figures/#how-states-answer', ''), ('Who’s organised', '/spectre/strikes/figures/#who-s-organised', 'unions'), ('The wage share', '/spectre/strikes/figures/#the-wage-share', ''), ('The United States, close up', '/spectre/strikes/figures/#close-up-the-united-states', '')]),
        ('runs', 'strait', 'What it runs on', '/atlas/infrastructure/', 'The places everything else waits for. Close one and see what stops down the line.', [
            ('The places, in 3D', '/atlas/infrastructure/', 'map'), ('Ports', '/atlas/infrastructure/#ports', 'list'), ('Mines', '/atlas/infrastructure/#mines', 'list'), ('Headquarters', '/atlas/infrastructure/#headquarters', '50 buildings'), ('Straits and oil', '/atlas/narrows/', 'map'), ('What stops if you do', '/spectre/chokepoints/', 'map')]),
    ],
    'build': [
        ('plan', 'matrix', 'The plan', '/plan/', 'An economy planned in hours of labour, paid in vouchers and steered by what people actually take.', [
            ('Run a whole economy', '/plan/engine/#ops', '71 industries'), ('Set it up for your own group', '/experiments/cybersyn/', 'free'), ('The laws it runs on', '/plan/theory/#the-laws', ''), ('The objections', '/plan/theory/#the-objections-and-where-they-stand', 'Mises and Hayek'), ('Where the model’s weak', '/plan/engine/#limits', '')]),
        ('futures', 'rail', 'Futures', '/futures/', 'What we could build if nobody had to make a profit on it, worked out in full.', [
            ('A railway round the world', '/futures/world-rail/', ''), ('Repairing the Earth', '/futures/repairing-the-earth/', ''), ('Fusion power', '/futures/fusion/', ''), ('Terraforming Mars', '/futures/terraforming-mars/', ''), ('A town under Europa', '/futures/europa/', ''), ('The Dyson swarm', '/futures/dyson-swarm/', ''), ('All of them', '/futures/', '14')]),
        ('drone', 'drone', 'Build a drone', '/experiments/drone/', 'A camera drone you can print and solder yourself, part by part.', [
            ('The design', '/experiments/drone/#the-design', 'under 250 g'), ('What to buy', '/experiments/drone/#what-to-buy', '$240–520'), ('Put it together', '/experiments/drone/#put-it-together', ''), ('Learn to fly it', '/experiments/drone/#set-it-up-and-learn-to-fly', ''), ('Fly it legally', '/experiments/drone/#fly-it-legally', 'by country'), ('Bigger cameras', '/experiments/drone/#bigger-cameras', '')]),
        ('world', 'share', 'A plan for everybody', '/plan/world/', 'Everybody’s work as dots, a billion hours each. Share it out and see how long a week we’d all have.', [
            ('Share the world’s work out', '/plan/world/', 'try it'), ('What the theory says', '/plan/theory/', ''), ('The world grid', '/futures/world-grid/', 'power'), ('The places it depends on', '/atlas/infrastructure/', 'map')]),
        ('games', 'lightsout', 'Games', '/lights-out/', 'The stars are going out in a line that points at us. Or ring the sun with mirrors, if the council lets you.', [
            ('Technate', '/technate/', 'an hour and a half'), ('Lights out', '/lights-out/', 'nine chapters', 'lightsout'), ('Swarm', '/swarm/', '15 minutes', 'mirrors'), ('Night shift', '/night-shift/', 'you have eight minutes'), ('Petrograd, 1917', '/petrograd/', 'walk through it'), ('Never Built', '/never-built/', 'fly through it')]),
    ],
    'act': [
        ('circle', 'circle', 'Study circles', '/circle/', 'Read a text a week and argue about it. Two people is enough to start.', [
            ('New to Marxism', '/circle/#ci-first', '8 weeks'), ('The communist left', '/circle/#ci-left', '8 weeks'), ('Capital, all three volumes', '/circle/#ci-economy', '8 weeks'), ('Running a circle', '/circle/#running-a-circle', 'how to'), ('Open your circle’s link', '/circle/#ci-open', '')]),
        ('talk', 'seats', 'Somewhere to talk', '/rooms/', 'In public on Mass, or behind a closed door in a Council room. Neither asks for your email or your phone number.', [
            ('Open a private room', '/rooms/', 'only the members'), ('Say something in public', '/mass/?v=write', 'anybody can read it'), ('Read what’s there', '/mass/', ''), ('Hold a secret ballot', '/ballot/', 'for a branch or a co-op'), ('Get the newsletter', 'https://technicalinvariance.substack.com/subscribe', 'every week')]),
        ('protest', 'crowd', 'Going to a protest', '/safety/', 'One sheet, so you can print it and put it in your pocket.', [
            ('Before you go', '/safety/#before-you-go', ''), ('Your phone', '/safety/#your-phone', ''), ('What to bring and wear', '/safety/#what-to-bring-and-wear', ''), ('During', '/safety/#during', ''), ('If you’re stopped or detained', '/safety/#if-you-are-stopped-or-detained', ''), ('Clean your photos after', '/safety/photos/', 'in your browser')]),
        ('digital', 'signals', 'Digital security', '/safety/digital/', 'Your phone tells people where you are. How to make it stop, and how to keep a group’s chats to yourselves.', [
            ('Who are you hiding from?', '/safety/digital/#first-who-are-you-hiding-from', 'start here'), ('Messaging', '/safety/digital/#messaging', ''), ('Your phone and computer', '/safety/digital/#your-phone-and-computer', ''), ('Browsing and reading', '/safety/digital/#browsing-and-reading', ''), ('If a device is taken', '/safety/digital/#if-a-device-is-taken', ''), ('Where the law is against you', '/safety/digital/#where-the-law-is-against-you', '')]),
    ],
}


# id: (kind, the line under the name, [the count at the foot], columns)
ABOUT = {
    'tia': ('Main app', 'Phone · tablet · computer', (f'{NW} full texts', '149 events on the map'), 2), 'pluribus': ('Answers', 'On your own device, or Fast', (f'{NP:,} passages', f'from {NW} works'), 1),
    'mass': ('Public board', 'Anybody can read it', ('Up and down', 'both numbers shown'), 1), 'rooms': ('Group chat', 'Only the members can read it', ('Encrypted', 'run by vote'), 1),
    'sovnet': ('Browser', 'Windows · Mac · Linux · Android', ('Free', 'nobody makes money from it'), 1), 'samizdat': ('Toolkit', 'Print it, clean it, pass it on', ('4 tools', 'in your browser'), 2),
    'motion': ('The book', 'Volumes one and two, 1867 and 1885', ('54 chapters', 'every one drawn'), 2), 'models': ('Theory, running', 'Volumes one to three', ('5 models', '3 calculators'), 1),
    'profits': ('Who owns it', 'One year’s profit', ('500 companies', '$2.4 trillion'), 1), 'strikes': ('Class struggle', '1969 to 2024', ('127 countries', 'year by year'), 2), 'runs': ('Infrastructure', 'Straits · ports · mines · industries', ('3 maps', '50 headquarters'), 2),
    'plan': ('Planning', 'An economy run on hours', ('71 industries', 'real figures from 2019'), 2), 'futures': ('What for', 'Mars · Europa · the Sahara', ('14 projects', 'worked out in full'), 1), 'drone': ('Hardware', 'Under 250 g, with GPS', ('$240–520', 'in parts'), 1),
    'world': ('Planning', 'The whole world’s work, 2024', ('83 countries', '50 kinds of work'), 2), 'games': ('Games', 'In your browser', ('5 to play', 'nothing to install'), 2),
    'protest': ('Safety', 'Before, during and after', ('One sheet', 'fits in a pocket'), 2), 'digital': ('Safety', 'Phones · chats · accounts', ('7 parts', 'start with the first'), 2), 'circle': ('Learning', 'A text a week', ('3 tracks', '8 weeks each'), 2), 'talk': ('Talking', 'Public or private', ('2 places', 'no email'), 2),
}


def _tia():
    return ('<div class="cd-wall" aria-hidden="true" data-wall></div><div class="cd-phones" aria-hidden="true">' + ''.join(f'<i><img src="/assets/cards/tia-{n}.webp" alt="" width="585" height="1266"></i>' for n in ('map', 'read', 'ask')) + '</div>')


def _ask():
    return '<form class="cd-ask" data-ask action="/librarian/" role="search"><label for="cd-askq">Ask Pluribus</label><input id="cd-askq" type="text" maxlength="400" autocomplete="off" enterkeyhint="go" placeholder="why do I hate my job?"><button>Ask</button></form>'


SHEETS = [('Print the Manifesto', '/press/?t=/archive/marx/communist-manifesto/', 'a booklet to fold', 'booklet'), ('Clean a photo', '/safety/photos/', 'place, time and faces', 'photo'),
          ('Pass a text to another phone', '/share/', 'no internet', 'code'), ('Receive one', '/share/#receive', 'point your camera', 'code'), ('Carry the archive', '/carry/', 'in case the site goes', 'spines')]


def sheets():
    return '<div class="cd-sheets" aria-hidden="true">' + ''.join(f'<i><canvas data-art="{a}"></canvas></i>' for a in ('booklet', 'photo', 'code', 'spines')) + '</div>'


def page(k, name, line, every=()):
    """a shelf of cards like the Index of Marxists: number and kind, a picture, the name, a line about it, what you can open, and a count"""
    out = []
    for i, (cid, art, title, href, text, items) in enumerate(CARDS[k]):
        kind, under, (n, rest), cols = ABOUT[cid]
        pic = f'<canvas data-art="{art}"></canvas>' if art else _tia() if cid == 'tia' else sheets()
        li = ''.join(f'<li><a href="{esc(r[1])}"{f' data-pic="{r[3]}"' if len(r) > 3 else ""}>{esc(r[0])}</a>{f" <i>{esc(r[2])}</i>" if r[2] else ""}</li>' for r in (items or SHEETS))
        name_ = f'<a href="{href}">{esc(title)}</a>' if href else esc(title)
        out.append(f"""<article id="{cid}" class="cd cd-{cid}{" two" if cols == 2 else ""}{" alone" if not href else ""}"><div class="cd-top"><span>No. {i + 1:02d}</span><span>{esc(kind)}</span></div>
<div class="cd-pic" aria-hidden="true">{pic}</div>
<div class="cd-body"><div class="cd-say"><h2>{name_}</h2><p class="cd-yr">{esc(under)}</p><p class="cd-text">{esc(text)}</p>{_ask() if cid == "pluribus" else ""}</div><ul>{li}</ul><p class="cd-cnt"><b>{esc(n)}</b> · {esc(rest)}</p></div></article>""")
    return f'<div class="cd-index" data-hub="{k}"><header class="cd-head"><h1>{esc(name)}</h1><p>{esc(line)}</p></header><div class="cd-grid">' + chr(10).join(out) + '</div></div>\n<script src="/assets/cards.js?v=__CARDS__" defer></script>'
