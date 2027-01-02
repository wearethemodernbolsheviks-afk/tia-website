"""Study circles: three reading tracks, a text a week. The page (assets/circle/circle.js) runs the meeting; the texts, the questions and the
passages to read out (content/circle.json, from tools/circle_read.py) go into assets/circle/tracks.json. Writes circle/index.html.
Run from build_archive.py after the reading pages exist (it looks up chapter anchors in them), or alone:
    python3 tools/build_circle.py
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

DESC = 'Get a few people round a table, or on a call. This page runs the meeting: who opens, what to read out, what to ask, and whose turn it is.'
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
              'Look at the list of the five features in chapter 7. Which would you keep for today’s world, and what would you add?'], ('/spectre/capital/', 'The map of capital: 500 of the biggest US companies')),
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


SAY = {'first': 'If it’s all new to you. The Manifesto, the heart of Capital, the state and the war.', 'left': 'The people who broke with Moscow from the left, and why they did.', 'economy': 'All three volumes of Capital, a piece at a time.'}
PART = {'first': {3: 'What a commodity is', 4: 'The working day'},
        'economy': {1: 'The fetish', 2: 'Money becomes capital', 3: 'The rate of exploitation', 4: 'Machines', 5: 'The reserve army', 6: 'The two departments', 7: 'Prices and the average profit', 8: 'The falling rate of profit'}}


def build():
    v = lambda p: hashlib.sha1((ROOT / p).read_bytes()).hexdigest()[:10]
    reads, out = json.loads((ROOT / 'content/circle.json').read_text(encoding='utf-8')), {}
    for tr in TRACKS:
        weeks = []
        for i, (title, path, head, read, qs, extra) in enumerate(tr['weeks'], 1):
            who = 'Karl Marx and Friedrich Engels' if 'manifesto' in path else WHO.get(path.split('/')[2], '')
            weeks.append({'title': title, 'by': who, 'part': PART.get(tr['id'], {}).get(i), 'href': path + anchor(path, head), 'read': read, 'qs': qs, 'pass': reads[tr['id']][i - 1], 'extra': extra})
        out[tr['id']] = {'title': tr['title'], 'say': SAY[tr['id']], 'blurb': tr['blurb'], 'weeks': weeks}
    (ROOT / 'assets/circle/tracks.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    doc = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self' wss://invariancetech.info wss://www.invariancetech.info; frame-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="referrer" content="same-origin"><meta name="theme-color" content="#0C4B37"><title>Study circle · Technical Invariance Authority</title>
<meta name="description" content="{DESC}"><link rel="canonical" href="https://invariancetech.info/circle/"><link rel="icon" type="image/png" href="/assets/favicon_32.png?v=3"><link rel="manifest" href="/manifest.webmanifest">
<meta property="og:title" content="Study circle"><meta property="og:description" content="{DESC}"><meta property="og:type" content="website"><meta property="og:url" content="https://invariancetech.info/circle/"><meta property="og:image" content="https://invariancetech.info/assets/circle/og.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/assets/fonts/fonts.css"><link rel="stylesheet" href="/assets/circle/circle.css?v={v('assets/circle/circle.css')}"></head>
<body data-v="{v('assets/circle/tracks.json')}"><canvas id="cv" role="img" aria-label="A round table made of dots, with a seat for everybody. The dots go out as the time runs down."></canvas>
<header class="bar"><a href="/" aria-label="Technical Invariance Authority"><span class="w">Technical Invariance Authority</span><span class="s">TIA</span></a><span class="gap"></span><button type="button" id="al">All the weeks, written out</button></header>
<main id="p"><h1>Study circle</h1><noscript><p>This needs JavaScript. <a href="/archive/">The texts are all here</a>.</p></noscript></main><div id="c" hidden></div><div id="fl" role="status" hidden></div>
<section id="list" hidden><div class="x"><button type="button" id="pr">Print</button><button type="button" id="lx">Close</button></div><h2>All the weeks</h2>
<p>Four to ten people is about right. Everybody reads before the meeting and marks the bits they didn’t get, because those are the best ones to bring. Somebody different opens each week. The questions are there to start you off, so if you end up somewhere else, good.</p><div id="all"></div></section>
<script src="/assets/circle/circle.js?v={v('assets/circle/circle.js')}"></script></body></html>
"""
    d = ROOT / 'circle'; d.mkdir(exist_ok=True); (d / 'index.html').write_text(doc, encoding='utf-8')
    return sum(len(t['weeks']) for t in TRACKS)


if __name__ == '__main__':
    print(build())
