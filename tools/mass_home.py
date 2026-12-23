"""The home page in the Masses look: one stage of 30,000 dots, and eight chapters that each give them another shape (assets/mass.js, assets/mass.css)."""
import html


def _links(rows):
    return '<ul class="mx-l">' + ''.join(f'<li><a href="{u}"><span>{html.escape(t)}</span><em>{html.escape(str(n))}</em></a></li>' for t, u, n in rows) + '</ul>'


def body(facts, paths, basics, cap, stk, chk):
    """facts: dict of counts. paths: [(title, blurb, first url, how many)]. basics: [(title, url, note)]. cap, stk, chk: the three readings from the analysis page."""
    f = facts
    ch = []

    def chapter(form, title, text, extra, key='', col='', cls=''):
        ch.append(f'<section class="mx-ch{cls}" data-form="{form}"{f" data-key={key}" if key else ""}{f" data-col={col}" if col else ""}><div class="mx-t">'
                  f'<h2>{title}</h2><p>{text}</p>{extra}</div></section>')

    chapter('clusters', 'Read them whole', f'{f["texts"]} complete texts, {f["words"]} words, from the Greeks to the communist left. Read or listen, download them, take them offline. You don’t need an account.',
            _links([(t, u, f'{n} texts') for t, _, u, n in paths]) + '<p class="mx-b"><a class="mx-go" href="/archive/">All the writers</a><a class="mx-go alt" href="/archive/all/">All the texts</a></p>', 'writer', 'tradition')
    chapter('marx', 'Start with Marx', 'If you’ve never read any of it, these five will get you a long way. The Manifesto takes about an hour.', _links(basics)
            + '<p class="mx-b"><a class="mx-go" href="/archive/marx/communist-manifesto/">Begin with the Manifesto</a><a class="mx-go alt" href="/circle/">Read it with a group</a></p>', 'tradition', 'tradition')
    chapter('columns', 'Then look at capital now', 'The books say what to look for. These pages count it, from company filings, labour statistics and trade tables.',
            f'<dl class="mx-n"><div><dt><a href="/spectre/capital/">Profit of the S&amp;P 500, last annual reports</a></dt><dd>{cap}</dd></div><div><dt><a href="/spectre/strikes/">Major US stoppages</a></dt><dd>{stk}</dd></div>'
            f'<div><dt><a href="/spectre/chokepoints/">Chokepoints between industries</a></dt><dd>{chk}</dd></div></dl><p class="mx-b"><a class="mx-go" href="/analysis/">All the analysis</a></p>', 'tradition', 'tradition')
    chapter('globe', 'Where it happened', f'{f["events"]} uprisings and turning points, {f["parties"]} parties and {f["wars"]} wars on one globe, year by year since 1776. Four revolutions are told day by day.',
            _links([('Paris, 1871', '/uprisings/paris-commune-1871/', '72 days'), ('Petrograd, 1917', '/uprisings/october-1917/', 'October'), ('Germany, 1918', '/uprisings/german-revolution-1918/', '1918–19'), ('Turin, 1920', '/uprisings/turin-1920/', 'the factories')])
            + '<p class="mx-b"><a class="mx-go" href="/atlas/">Open the atlas</a></p>', 'tradition', 'subject')
    chapter('rings', 'Plan past it', 'What would it take to run an economy on hours of work and not on money? We built one you can break.',
            _links([('The cybernetic plan', '/plan/', '71 industries'), ('Models: theory you can run', '/models/', 'Marx’s own numbers'), ('Futures', '/futures/', 'Mars, fusion, rail'), ('Cybersyn', '/experiments/cybersyn/', 'for co-operatives')])
            + '<p class="mx-b"><a class="mx-go" href="/plan/">Run the plan</a></p>', 'subject', 'subject')
    chapter('star', 'Do something with it', 'Things a group needs, free to use and copy.',
            _links([('Going to a protest', '/safety/', 'one sheet'), ('Keeping your group safe online', '/safety/digital/', 'guide'), ('Council rooms', '/rooms/', 'encrypted, run by vote'), ('Photo cleaner', '/safety/photos/', 'in your browser'), ('Samizdat press', '/press/', 'print at home')])
            + '<p class="mx-b"><a class="mx-go" href="/circle/">Start a study circle</a></p>', 'tradition', 'tradition')
    chapter('bands', 'What we make of it', 'Our own writing on the crisis, the war and the programme, and our films.',
            _links([('Writing', '/dispatches/', 'Substack'), ('Films', '/dispatches/#video', 'YouTube'), ('Who we are', '/about/', 'About'), ('The Bolshevik cap', '/shop/', 'Shop')])
            + '<p class="mx-b"><a class="mx-go" href="/dispatches/">Read the latest</a></p>', 'tradition', 'tradition', ' mx-last')

    return f"""<div class="mx-home">
<div class="mx-stage">
  <div class="mx-panel" id="mx-panel"><div class="mx-ph"><b>Arrange the archive</b><button type="button" class="mx-tog" aria-controls="mx-panel" aria-label="Show or hide the panel"></button></div>
    <p class="mx-h">Form</p><div class="mx-forms mx-g"></div><p class="mx-h">Shape</p><div class="mx-shapes mx-g"></div>
    <p class="mx-ans" aria-live="polite"></p>
    <p class="mx-h">Axes</p><label class="mx-s"><span>Group by</span><select name="group"></select></label><label class="mx-s"><span>Colour by</span><select name="colour"></select></label>
    <p class="mx-h mx-list-h"></p><ul class="mx-list"></ul>
    <p class="mx-foot">A sample: at most 450 paragraphs from any one text, so the long books don’t drown the short ones.</p></div>
  <div class="mx-hist" role="group" aria-label="Decades. Click one to light it"></div>
</div>
<section class="mx-ch mx-first" data-form="emblem"><div class="mx-t"><h1>An organization for world revolution</h1>
  <p>Every dot is a paragraph from our archive. There are 30,000 of them, by {f["writers"]} writers. Click one to read it.</p>
  <p class="mx-b"><a class="mx-go" href="/archive/marx/communist-manifesto/">Start reading</a><a class="mx-go alt" href="/analysis/">See capital now</a><button type="button" class="mx-go alt mx-tog mx-only-s">Arrange the dots</button></p></div></section>
{''.join(ch)}
</div>"""
