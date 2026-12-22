"""Study circles: three guided reading tracks, a text a week with questions for discussion, progress kept on the reader's
own device (localStorage, nothing sent anywhere). Writes circle/index.html.
Run from build_archive.py after the reading pages exist (it looks up chapter anchors in them), or alone:
    python3 tools/build_circle.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

C1, C2, C3 = '/archive/marx/capital-volume-one/', '/archive/marx/capital-volume-two/', '/archive/marx/capital-volume-three/'

# each week: (title of the reading, path, heading to jump to or None, what to read, questions, a model or page to try)
TRACKS = [
    {
        'id': 'first', 'title': 'First steps', 'colour': '#FF2A2A',
        'blurb': 'Eight weeks for a group that is new to Marxism: the Manifesto, the core of Capital, the state, imperialism and the war.',
        'weeks': [
            ('Manifesto of the Communist Party', '/archive/marx/communist-manifesto/', None, 'All of it: about forty pages.',
             ['What does the Manifesto mean by a class, and which classes does it think will decide its own century?',
              'Why does it spend pages praising the bourgeoisie before it condemns it?',
              'Which of its descriptions of capitalism fit the world now, and which do not? Be specific.'], None),
            ('Socialism: Utopian and Scientific', '/archive/engels/socialism-utopian-and-scientific/', None, 'All three parts.',
             ['What separates the utopians from what Engels calls scientific socialism? Is it a question of goals or of method?',
              'Engels finds a contradiction between production that has become social and appropriation that is still private. What does he mean, and where would you look for it today?',
              'What does he say will happen to the state, and why?'], None),
            ('Capital, Volume I', C1, 'PART I', 'Chapter 1, sections 1 and 2: the commodity and the two-fold character of labour.',
             ['What is the difference between use-value and value? Why can’t the value of a thing be seen by looking at it?',
              'Why does Marx insist on socially necessary labour time and not just labour time?',
              'Think of something you bought this week. What would it mean to say that its price expresses a relation between people?'], None),
            ('Capital, Volume I', C1, 'CHAPTER TEN', 'Chapter 10, the working day. Read sections 1, 2 and 6; skim the rest for the reports.',
             ['Where does the limit of the working day come from, according to Marx? Who sets it, and how?',
              'Marx writes that between equal rights, force decides. What are the two rights he means?',
              'How long is a working day now where you live, once commuting, unpaid overtime and being reachable are counted?'], ('/models/working-day/', 'Model: the working day')),
            ('The Right to Be Lazy', '/archive/lafargue/the-right-to-be-lazy/', None, 'All of it: it is short and meant to be funny.',
             ['Lafargue blames the workers’ own love of work for their misery. Is he serious? What is he aiming at?',
              'What would he say about the five-day week, or about “productivity” today?',
              'If machines can do more of the work, why do people not work less? What answer does the pamphlet give, and what answer would you?'], None),
            ('The State and Revolution', '/archive/lenin/the-state-and-revolution/', None, 'Chapters 1 to 3.',
             ['What is the state, for Lenin, and where does it come from?',
              'Why does he say the existing state cannot simply be taken over and used? What did the Paris Commune do instead?',
              'Lenin wrote this in hiding in August and September 1917. How does that change the way you read it?'], ('/uprisings/paris-commune-1871/', 'The Paris Commune, day by day')),
            ('Imperialism, the Highest Stage of Capitalism', '/archive/lenin/imperialism-the-highest-stage-of-capitalism/', None, 'Chapters 1, 3, 4 and 7.',
             ['What does Lenin mean by finance capital, and how does it differ from capital in Marx’s time?',
              'Why does the export of capital matter more to him than the export of goods?',
              'Look at the list of the five features in chapter 7. Which would you keep for today’s world, and what would you add?'], ('/spectre/capital/', 'The map of capital: the 500 biggest US companies')),
            ('The Crisis in the German Social-Democracy', '/archive/luxemburg/junius-pamphlet/', None, 'Chapters 1, 2 and 8.',
             ['Luxemburg wrote this in prison in 1915. What does she accuse the leaders of the German party of?',
              'What does she mean by the choice between socialism and barbarism?',
              'Why did the parties of the Second International vote for the war, when they had promised to oppose it?'], ('/uprisings/german-revolution-1918/', 'The German revolution, 1918–19')),
        ],
    },
    {
        'id': 'left', 'title': 'The communist left', 'colour': '#4DA3FF',
        'blurb': 'Eight weeks on the current that broke with the Communist International from the left: the party, democracy, the councils, Russia.',
        'weeks': [
            ('Critique of the Gotha Programme', '/archive/marx/critique-of-the-gotha-programme/', None, 'All of it.',
             ['What does Marx object to in the phrase “the undiminished proceeds of labour”?',
              'What is the difference between the first and the higher phase of communist society? What are labour certificates for?',
              'What does Marx mean by the revolutionary dictatorship of the proletariat, and why does he put it between capitalism and communism?'], ('/plan/', 'The cybernetic plan')),
            ('Seize Power or Seize the Factory?', '/archive/bordiga/seize-power-or-seize-the-factory/', None, 'All of it.',
             ['What is Bordiga’s argument against making the factory council the centre of the revolution?',
              'What does the occupation of a factory change, and what does it leave the same?',
              'Read it beside the occupation of the factories in September 1920. How did events bear on the argument?'], ('/uprisings/turin-1920/', 'The occupation of the factories, 1920')),
            ('Open Letter to Comrade Lenin', '/archive/gorter/open-letter-to-comrade-lenin/', None, 'All of it; read Lenin’s “Left-Wing” Communism, chapters 5 to 7, beside it.',
             ['What is Gorter’s case against working in the old unions and in parliament?',
              'Why does he think Western Europe is different from Russia?',
              'Where do Gorter and Lenin agree, and where is the disagreement real?'], None),
            ('Party and Class', '/archive/bordiga/party-and-class/', None, 'All of it.',
             ['Why does Bordiga say the class exists as a class only through the party? What does he mean by that?',
              'How does this differ from the idea that the party should represent the opinions of the workers?',
              'What is the party for, between revolutions?'], None),
            ('The Democratic Principle', '/archive/bordiga/the-democratic-principle/', None, 'All of it.',
             ['What is the democratic principle that Bordiga criticises, and why does he think it cannot be the basis of a revolutionary organisation?',
              'What does he propose in its place?',
              'Majority votes are used inside parties, unions and councils. Where does Bordiga think counting heads is useful, and where not?'], None),
            ('The Lyon Theses', '/archive/bordiga/the-lyon-theses/', None, 'Parts I and II: general and international questions.',
             ['These theses were the left’s platform at the Communist Party of Italy’s congress in 1926. What do they say about the tactics of the united front and workers’ government?',
              'What do they say about the Russian question, two years after Lenin’s death?',
              'Why did the left lose the congress, and what happened to it afterwards?'], None),
            ('Dialogue with Stalin', '/archive/icp/dialogue-with-stalin/', None, 'The first day, and as much of the second as you can.',
             ['Stalin wrote in 1952 that the law of value still operated in the Soviet economy. What does Bordiga make of that admission?',
              'Why does he say the Soviet Union was capitalist, and what kind of capitalism?',
              'What would a society look like in which the law of value no longer operated?'], ('/plan/', 'The cybernetic plan')),
            ('The Fundamentals of Revolutionary Communism', '/archive/icp/the-fundamentals-of-revolutionary-communism/', None, 'All of it.',
             ['Why does the text call the political party and the class state the essential forms of the revolution, rather than the local commune, the union or the factory?',
              'What does it say about “factory socialism” and council economy? Compare it with week 2.',
              'After eight weeks: what in this tradition do you find most convincing, and what would you want to argue about?'], None),
        ],
    },
    {
        'id': 'economy', 'title': 'Political economy', 'colour': '#B48CFF',
        'blurb': 'Eight weeks through the three volumes of Capital, each week beside a model you can run on the same argument.',
        'weeks': [
            ('Capital, Volume I', C1, 'SECTION 4: THE FETISHISM', 'Chapter 1, section 4: the fetishism of commodities.',
             ['Why do the relations between people who make things appear as relations between the things themselves?',
              'What do Robinson Crusoe and the medieval manor show by contrast?',
              'What would make the social character of labour visible again?'], None),
            ('Capital, Volume I', C1, 'PART II', 'Chapters 4 to 6: money becomes capital.',
             ['What is the difference between C–M–C and M–C–M′? Where does the extra come from?',
              'Why can’t surplus-value come from buying cheap and selling dear?',
              'What makes labour-power a peculiar commodity? What is its value, and what is its use?'], None),
            ('Capital, Volume I', C1, 'CHAPTER EIGHT', 'Chapters 8 and 9: constant and variable capital, the rate of surplus-value.',
             ['Why does Marx call the capital spent on means of production constant, and the capital spent on wages variable?',
              'How do you calculate the rate of surplus-value? Try it on the example of the spinning mill.',
              'What does the rate of surplus-value measure that the rate of profit hides?'], ('/models/working-day/', 'Model: the working day')),
            ('Capital, Volume I', C1, 'PART IV', 'Chapters 12 to 15, skimming chapter 15: relative surplus-value, co-operation and machinery.',
             ['What is relative surplus-value, and why does it depend on making the workers’ means of life cheaper?',
              'Why does machinery not shorten the working day, in Marx’s account?',
              'Which of his descriptions of the factory would fit a warehouse or an office today?'], ('/models/working-day/', 'Model: the working day')),
            ('Capital, Volume I', C1, 'CHAPTER TWENTY-FIVE', 'Chapter 25: the general law of capitalist accumulation.',
             ['What is the industrial reserve army, and what does it do to wages?',
              'Why does Marx say that accumulation of wealth at one pole is accumulation of misery at the other?',
              'Look at the US data in the Goodwin model. Does the cycle of wages and employment behave the way chapter 25 says?'], ('/models/goodwin/', 'Model: the growth cycle')),
            ('Capital, Volume II', C2, 'PART III', 'Chapters 20 and 21, sections on the schemes: simple and expanded reproduction.',
             ['What are the two departments, and what must each buy from the other for the economy to carry on?',
              'What is the condition for simple reproduction? Check it with the numbers.',
              'Why did later Marxists find in these schemes an argument about crises and about markets abroad?'], ('/models/reproduction/', 'Model: the reproduction schemes')),
            ('Capital, Volume III', C3, 'PART II', 'Chapters 8 to 10: the average rate of profit and prices of production.',
             ['Why must capitals with different compositions earn the same rate of profit?',
              'How does surplus-value move between branches through prices? Use Marx’s table of five capitals.',
              'Why is the total of prices still equal to the total of values, and the total of profit to the total of surplus-value?'], ('/models/prices/', 'Model: values into prices')),
            ('Capital, Volume III', C3, 'PART III', 'Chapters 13 to 15: the law of the falling tendency of the rate of profit.',
             ['Why does a rising composition of capital tend to lower the rate of profit?',
              'What are the counteracting causes, and could they hold the rate up for good?',
              'Look at the US rate of profit since 1946. What does it show, and what can it not show?'], ('/models/profit-rate/', 'Model: the falling rate of profit')),
        ],
    },
]


WHO = {'marx': 'Karl Marx', 'engels': 'Friedrich Engels', 'lafargue': 'Paul Lafargue', 'lenin': 'V. I. Lenin', 'luxemburg': 'Rosa Luxemburg',
       'bordiga': 'Amadeo Bordiga', 'gorter': 'Herman Gorter', 'icp': 'International Communist Party'}


def anchor(path, head):
    """The id of the first heading in a reading page that starts with `head`, so the link opens at the right chapter."""
    if not head:
        return ''
    f = ROOT / path.strip('/') / 'index.html'
    if not f.exists():
        return ''
    m = re.search(r'<h2 id="(p\d+)">' + re.escape(head), f.read_text(encoding='utf-8'))
    return '#' + m.group(1) if m else ''


CSS = """
.ci-intro { margin-top: 26px; display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(0, 1fr); gap: 28px; align-items: start; }
.ci-how { padding: 18px 20px; border: 1px solid var(--line, #262626); background: var(--panel, #0D0D0D); }
.ci-how h2 { margin: 0 0 8px; font-family: var(--mono); font-size: 13px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--red, #FF2A2A); }
.ci-how ol { margin: 0; padding-left: 20px; font-family: var(--serif); font-size: 16px; line-height: 1.55; color: var(--ink, #EDE6DC); }
.ci-how p { margin: 10px 0 0; font-family: var(--mono); font-size: 12px; line-height: 1.5; color: var(--mute, #8A807A); }
.ci-tabs { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 8px; margin: 0 0 18px; align-self: start; }
.ci-tabs button { display: flex; flex-direction: column; gap: 4px; padding: 14px 16px; border: 1px solid var(--line, #262626); border-top: 3px solid var(--c); background: none; color: var(--ink, #EDE6DC); text-align: left; cursor: pointer; font: inherit; }
.ci-tabs button[aria-selected="true"] { background: var(--panel, #0D0D0D); border-color: var(--c); }
.ci-tabs b { font-family: var(--mono); font-weight: 400; font-size: 18px; color: #FFFFFF; }
.ci-tabs small { font-family: var(--mono); font-size: 12px; color: var(--c); }
.ci-bar { height: 4px; background: #262626; margin-top: 6px; } .ci-bar i { display: block; height: 100%; width: 0; background: var(--c); transition: width 0.3s; }
.ci-track[hidden] { display: none; }
.ci-track > p { max-width: 46em; margin: 0 0 18px; font-family: var(--serif); font-size: 18px; line-height: 1.55; color: var(--ink, #EDE6DC); }
.ci-weeks { list-style: none; margin: 0; padding: 0; display: grid; gap: 14px; }
.ci-wk { display: grid; grid-template-columns: 74px minmax(0, 1fr); gap: 18px; padding: 20px 22px; border: 1px solid var(--line, #262626); border-left: 4px solid var(--c); background: var(--panel, #0D0D0D); }
.ci-wk.done { opacity: 0.62; }
.ci-n { font-family: var(--mono); font-size: 12px; letter-spacing: 0.12em; text-transform: uppercase; color: var(--c); }
.ci-n b { display: block; font-size: 40px; font-weight: 400; line-height: 1; letter-spacing: -0.03em; color: #FFFFFF; }
.ci-wk h3 { margin: 0; font-family: var(--serif); font-size: 22px; font-weight: 600; line-height: 1.25; }
.ci-wk h3 a { color: #FFFFFF; } .ci-wk h3 a:hover { color: var(--c); }
.ci-wk h3 small { display: block; margin-top: 2px; font-family: var(--mono); font-size: 12px; font-weight: 400; color: var(--mute, #8A807A); }
.ci-read { margin: 8px 0 0; font-family: var(--mono); font-size: 13px; color: var(--ink, #EDE6DC); }
.ci-q { margin: 12px 0 0; padding-left: 20px; font-family: var(--serif); font-size: 17px; line-height: 1.55; color: var(--ink, #EDE6DC); }
.ci-q li + li { margin-top: 6px; }
.ci-f { display: flex; flex-wrap: wrap; gap: 10px 18px; align-items: center; margin-top: 14px; font-family: var(--mono); font-size: 13px; }
.ci-f a { color: var(--c); }
.ci-f label { display: inline-flex; align-items: center; gap: 8px; cursor: pointer; color: var(--ink, #EDE6DC); }
.ci-f input { width: 18px; height: 18px; accent-color: var(--c); }
.ci-note { margin: 22px 0 0; font-family: var(--mono); font-size: 12px; color: var(--mute, #8A807A); }
.ci-note button { margin-left: 10px; padding: 4px 10px; border: 1px solid var(--line, #262626); background: none; color: var(--mute, #8A807A); font: inherit; cursor: pointer; }

.ci-share { margin-top: 26px; padding: 18px 20px; border: 1px solid var(--line, #262626); background: var(--panel, #0D0D0D); }
.ci-share h2 { margin: 0 0 6px; font-family: var(--mono); font-size: 13px; letter-spacing: 0.14em; text-transform: uppercase; color: var(--red, #FF2A2A); }
.ci-share p { margin: 0 0 10px; font-family: var(--serif); font-size: 16px; line-height: 1.5; color: var(--ink, #EDE6DC); }
.ci-row { display: flex; flex-wrap: wrap; gap: 8px; }
.ci-row input { flex: 1 1 220px; padding: 10px 12px; border: 1px solid #3A3A3A; background: #000000; color: #FFFFFF; font: 14px var(--mono); }
.ci-link { word-break: break-all; font-family: var(--mono) !important; font-size: 12px !important; color: #7FE3FF !important; }
@media (max-width: 800px) { .ci-intro { grid-template-columns: 1fr; } .ci-wk { grid-template-columns: 1fr; gap: 6px; } .ci-n b { display: inline; font-size: 28px; margin-right: 8px; } .ci-tabs button { min-width: 0; flex: 1 1 100%; } }
@media print { .ci-share, .ci-tabs, .ci-f label, .ci-note, .ci-how { display: none !important; } .ci-track[hidden] { display: block !important; } .ci-wk { break-inside: avoid; } }
"""

JS = r"""(function () {
  var KEY = 'tia-circle', st = {};
  try { st = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) { st = {}; }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} }
  var tabs = [].slice.call(document.querySelectorAll('.ci-tabs button')), tracks = [].slice.call(document.querySelectorAll('.ci-track'));
  function show(id) { tabs.forEach(function (b) { b.setAttribute('aria-selected', b.dataset.t === id ? 'true' : 'false'); }); tracks.forEach(function (t) { t.hidden = t.id !== 'ci-' + id; }); st._t = id; save(); }
  function count() { tabs.forEach(function (b) { var n = (st[b.dataset.t] || []).length, all = document.querySelectorAll('#ci-' + b.dataset.t + ' .ci-wk').length;
      b.querySelector('small').textContent = n ? n + ' of ' + all + ' weeks done' : all + ' weeks'; b.querySelector('.ci-bar i').style.width = (100 * n / all) + '%'; }); }
  tabs.forEach(function (b) { b.addEventListener('click', function () { show(b.dataset.t); }); });
  [].slice.call(document.querySelectorAll('.ci-wk input[type=checkbox]')).forEach(function (c) {
    var t = c.dataset.t, w = +c.dataset.w, li = c.closest('.ci-wk'), on = (st[t] || []).indexOf(w) >= 0; c.checked = on; li.classList.toggle('done', on);
    c.addEventListener('change', function () { var a = st[t] || (st[t] = []), i = a.indexOf(w); if (c.checked && i < 0) a.push(w); if (!c.checked && i >= 0) a.splice(i, 1); li.classList.toggle('done', c.checked); save(); count(); });
  });
  var rs = document.getElementById('ci-reset'); if (rs) rs.addEventListener('click', function () { var t = st._t; st = { _t: t }; save(); [].slice.call(document.querySelectorAll('.ci-wk input')).forEach(function (c) { c.checked = false; c.closest('.ci-wk').classList.remove('done'); }); count(); });

  // private links: the circle's place, encrypted with a passphrase the group shares. The secret travels in the part of
  // the link after '#', which browsers never send to any server.
  var te = new TextEncoder(), td = new TextDecoder();
  function b64(u) { return btoa(String.fromCharCode.apply(null, u)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); }
  function unb64(s) { s = s.replace(/-/g, '+').replace(/_/g, '/'); var b = atob(s), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; }
  function key(pass, salt) { return crypto.subtle.importKey('raw', te.encode(pass), 'PBKDF2', false, ['deriveKey']).then(function (k) {
      return crypto.subtle.deriveKey({ name: 'PBKDF2', salt: salt, iterations: 250000, hash: 'SHA-256' }, k, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']); }); }
  var sb = document.getElementById('ci-share-go'), out = document.getElementById('ci-share-out');
  if (sb && window.crypto && crypto.subtle) sb.addEventListener('click', function () {
    var pass = document.getElementById('ci-pass').value, note = document.getElementById('ci-note').value.slice(0, 280);
    if (pass.length < 8) { out.textContent = 'Use a passphrase of at least 8 characters, and tell it to the group in person.'; return; }
    var t = st._t || 'first', data = te.encode(JSON.stringify({ t: t, w: st[t] || [], n: note })), salt = crypto.getRandomValues(new Uint8Array(16)), iv = crypto.getRandomValues(new Uint8Array(12));
    key(pass, salt).then(function (k) { return crypto.subtle.encrypt({ name: 'AES-GCM', iv: iv }, k, data); }).then(function (ct) {
      var all = new Uint8Array(28 + ct.byteLength); all.set(salt, 0); all.set(iv, 16); all.set(new Uint8Array(ct), 28);
      var link = location.origin + '/circle/#c=' + b64(all); out.textContent = link;
      if (navigator.clipboard) navigator.clipboard.writeText(link).then(function () { out.textContent = link + '  (copied)'; }, function () {});
    });
  });
  var m = /[#&]c=([A-Za-z0-9_-]+)/.exec(location.hash), box = document.getElementById('ci-open');
  if (m && box && window.crypto && crypto.subtle) {
    box.hidden = false;
    document.getElementById('ci-open-go').addEventListener('click', function () {
      var all = unb64(m[1]), msg = document.getElementById('ci-open-out');
      key(document.getElementById('ci-open-pass').value, all.slice(0, 16)).then(function (k) { return crypto.subtle.decrypt({ name: 'AES-GCM', iv: all.slice(16, 28) }, k, all.slice(28)); }).then(function (pt) {
        var d = JSON.parse(td.decode(pt)); st[d.t] = (d.w || []).slice(); save(); show(d.t);
        [].slice.call(document.querySelectorAll('.ci-wk input[type=checkbox]')).forEach(function (c) { var on = (st[c.dataset.t] || []).indexOf(+c.dataset.w) >= 0; c.checked = on; c.closest('.ci-wk').classList.toggle('done', on); });
        count(); msg.textContent = 'Opened. Your circle is on week ' + (Math.max.apply(null, [0].concat(d.w || [])) + 1) + '.' + (d.n ? ' Note: ' + d.n : '');
        history.replaceState(null, '', '/circle/');
      }, function () { msg.textContent = 'That passphrase does not open this link.'; });
    });
  }
  var h = (location.hash || '').replace('#', ''); show(['first', 'left', 'economy'].indexOf(h) >= 0 ? h : (st._t || 'first')); count();
})();"""


def build():
    import build_archive as B
    esc = B.esc
    tabs, panels = '', ''
    for tr in TRACKS:
        tabs += (f'<button type="button" role="tab" data-t="{tr["id"]}" aria-controls="ci-{tr["id"]}" style="--c: {tr["colour"]}"><b>{esc(tr["title"])}</b>'
                 f'<small>{len(tr["weeks"])} weeks</small><span class="ci-bar"><i></i></span></button>')
        items = ''
        for i, (title, path, head, read, qs, extra) in enumerate(tr['weeks'], 1):
            href = path + anchor(path, head)
            who = 'Karl Marx and Friedrich Engels' if 'manifesto' in path else WHO.get(path.split('/')[2], '')
            items += (f'<li class="ci-wk" style="--c: {tr["colour"]}"><div class="ci-n">Week<b>{i:02d}</b></div><div>'
                      f'<h3><a href="{B.attr(href)}">{esc(title)}</a>{f"<small>{esc(who)}</small>" if who else ""}</h3>'
                      f'<p class="ci-read">Read: {esc(read)}</p>'
                      f'<ol class="ci-q">' + ''.join(f'<li>{esc(q)}</li>' for q in qs) + '</ol>'
                      f'<div class="ci-f"><a href="{B.attr(href)}">Open the text →</a>'
                      + (f'<a href="{B.attr(extra[0])}">{esc(extra[1])} →</a>' if extra else '') +
                      f'<label><input type="checkbox" data-t="{tr["id"]}" data-w="{i}"> Done</label></div></div></li>')
        panels += (f'<section class="ci-track" id="ci-{tr["id"]}" role="tabpanel" style="--c: {tr["colour"]}"><p>{esc(tr["blurb"])}</p><ol class="ci-weeks">{items}</ol></section>')
    body = f"""<div class="dk-main">
  <section class="dk-hero">
    <p class="dk-kick">{B.dm()}Study circles{B.dm()}</p>
    <h1 class="dk-h1">Read together, a text a week</h1>
    <p class="dk-lede">Three reading tracks of eight weeks each, with what to read and questions to argue over. Meet once a week, in a room or a call. Tick off the weeks as you go: the ticks stay on this device and go nowhere else.</p>
  </section>
  <div class="ab-wrap">
    <div class="ci-intro">
      <div class="ci-tabs" role="tablist" aria-label="Reading tracks">{tabs}</div>
      <aside class="ci-how"><h2>Running a circle</h2><ol>
        <li>Keep it small: four to ten people.</li>
        <li>Everyone reads before the meeting. Mark the passages you did not understand; those are the best ones to bring.</li>
        <li>One person opens with ten minutes on the text, a different person each week.</li>
        <li>Use the questions to start, not to finish. Stay on the text before moving to the news.</li>
        <li>End by agreeing the next week’s reading.</li>
        <li>To keep talking between meetings, open a <a href="/rooms/">Council room</a>: private, no accounts, and the group decides everything by vote.</li>
      </ol><p>Print this page for the group: every track prints in full.</p></aside>
    </div>
    {panels}
    <p class="ci-note">Your progress is kept in this browser only.<button type="button" id="ci-reset">Clear it</button></p>
    <section class="ci-share" id="ci-open" hidden><h2>Open your circle's link</h2><p>Someone shared your circle's place. Enter the passphrase your group agreed.</p>
      <div class="ci-row"><input type="password" id="ci-open-pass" placeholder="Passphrase" autocomplete="off"><button type="button" class="dk-btn" id="ci-open-go">Open</button></div><p id="ci-open-out" aria-live="polite"></p></section>
    <section class="ci-share"><h2>Share your place privately</h2><p>Make a link that carries this track's ticked weeks and a short note, locked with a passphrase. Agree the passphrase in person. Nothing is stored on our server: the locked data travels inside the link itself, after the #, which browsers never send.</p>
      <div class="ci-row"><input type="password" id="ci-pass" placeholder="Passphrase, 8 characters or more" autocomplete="off"><input type="text" id="ci-note" maxlength="280" placeholder="Note (optional): next meeting, who opens"><button type="button" class="dk-btn" id="ci-share-go">Make the link</button></div>
      <p id="ci-share-out" class="ci-link" aria-live="polite"></p></section>
  </div>
</div>
<script>{JS}</script>"""
    out = B.page('Study circles · Technical Invariance Authority', 'Three eight-week reading tracks with questions for discussion: first steps, the communist left, and political economy beside models you can run.',
                 '/circle/', body, css=B.ABOUT_CSS + CSS, script=False, active='Archive')
    d = ROOT / 'circle'; d.mkdir(exist_ok=True)
    (d / 'index.html').write_text(out, encoding='utf-8')
    return sum(len(t['weeks']) for t in TRACKS)


if __name__ == '__main__':
    print(build())
