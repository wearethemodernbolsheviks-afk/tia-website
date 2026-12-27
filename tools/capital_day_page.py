"""Capital in motion, chapter 10: the working day (/capital/the-working-day/). Imported by build_archive.py, after the readers are built.
The day is 4,320 dots that rearrange as the argument goes on (assets/capital-day.js). Every quotation is looked up in the archive's own text of the chapter
when the page is built, and the build stops if a word is different. The whole chapter, German beside English, goes to assets/capital/10.json (tools/align.py pairs the paragraphs)."""
import html
import json
import re
from pathlib import Path
import align
ROOT = Path(__file__).resolve().parents[1]
esc = html.escape
EN_P, DE_P = '/archive/marx/capital-volume-one/', '/archive/werke/23-000/'
SECT = [('The limits of the working day', 'Die Grenzen des Arbeitstags'), ('The greed for surplus labour', 'Der Heißhunger nach Mehrarbeit'), ('Industries without legal limits', 'Englische Industriezweige ohne legale Schranke'), ('Day and night work', 'Tag- und Nachtarbeit'),
        ('Laws to make the day longer', 'Zwangsgesetze zur Verlängerung'), ('The Factory Acts, 1833 to 1864', 'Die englische Fabrikgesetzgebung'), ('What it did to other countries', 'Rückwirkung auf andre Länder')]

# ---------------------------------------------------------------- the witnesses: id, name, who, hours worked in one go, first hour on the clock (None: the text gives no hour, so the ring counts from zero), quote, what the text says
PEOPLE = [
    ('wood', 'William Wood', '9 years old, a potter’s boy', 15, 6, ['I work till 9 o’clock at night six days in the week. I have done so seven or eight weeks.'], 'He carried moulds to the drying room and back, from six in the morning until about nine at night. He’d started when he was seven years and ten months old.'),
    ('murray', 'J. Murray', '12 years old, in the potteries', 24, 6, ['I worked all night last night, till 6 o’clock this morning. I have not been in bed since the night before last.'], 'He usually came at six, sometimes at four. He got three shillings and sixpence a week and nothing extra for the nights.'),
    ('apsden', 'G. Apsden’s son', '7 years old, making wallpaper', 16, None, ['That boy of mine when he was 7 years old I used to carry him on my back to and fro through the snow, and he used to have 16 hours a day'], 'His father fed him on his knees while the boy stood at the machine, because it couldn’t be left.'),
    ('boy', 'A boy of 13', 'at a rolling mill, no name given', 18, 18, ['worked from 6 p.m. till 12 noon next day, for a week together'], 'The inspector’s report lists him with several others. One had done two days and two nights running when he was ten.'),
    ('baker', 'A London baker', 'at a good shop in the West End', 20, 23, ['generally begin work at 11 p.m.'], 'They baked until eight in the morning, then carried bread round until four, five, six or as late as seven in the evening. The ring shows seven. Then four to six hours’ sleep.'),
    ('walkley', 'Mary Anne Walkley', '20 years old, a dressmaker', 26.5, None, ['had worked without intermission for 26½ hours, with 60 other girls'], 'It was June 1863, and the ladies needed dresses for a ball in honour of the Princess of Wales. She fell ill on the Friday and died on the Sunday. Her madam was astonished that the work wasn’t finished.'),
    ('rail', 'Three railwaymen', 'a guard, a driver and a signalman', 50, None, ['At a certain point their labour-power failed. Torpor seized them. Their brain ceased to think, their eyes to see.'], 'Their eight hours had become 14, 18 and 20. On holiday trains it could be 40 or 50 without a break. Then came a crash with hundreds of dead, and a jury sent them to be tried for manslaughter.'),
]

NOW = [
    ('More than a third', 'of the world’s workers regularly do more than 48 hours a week.', [('International Labour Organization, 2023', 'https://www.ilo.org/publications/working-time-and-work-life-balance-around-world')]),
    ('6.8 hours', 'a week is what people in Britain who do unpaid overtime give away on average. In 2025 there were three and a half million of them. The mill owners in the inspectors’ sum got 5 hours and 40 minutes.', [('TUC, 2026', 'https://www.tuc.org.uk/news/tuc-uk-workers-put-ps28-billion-unpaid-overtime-last-year')]),
    ('13 hours', 'in one day for one employer has been legal in Greece since a law of October 2025. It’s limited to about 37 days a year, the worker has to agree, and it pays 40% extra. There were two general strikes against it that month.', [('Ius Laboris, 30 October 2025', 'https://iuslaboris.com/insights/four-day-weeks-and-13-hour-days-greece-introduces-major-labour-law-reform/'), ('AFP, October 2025', 'https://www.courthousenews.com/greece-lawmakers-back-plan-to-allow-13-hour-workday/')]),
    ('12 hours', 'breaks included, is the factory shift that Gujarat’s assembly voted for in September 2025. The week stays at 48. Karnataka had done much the same in 2023, and other Indian states have lengthened the day since.', [('Deccan Herald, 10 September 2025', 'https://www.deccanherald.com/india/gujarat/gujarat-assembly-passes-bill-increasing-daily-industrial-shift-timings-to-12-hours-3721323'), ('The Federal, November 2025', 'https://thefederal.com/category/business/centre-pushes-for-12-hour-work-tycoons-call-for-70-90-hour-workweeks-217304')]),
    ('8 hours', 'a day has been the rule in Germany since 1918. The government wants to count by the week, up to 48. A draft went round in the summer of 2026, and by November there was still no decision from the cabinet.', [('The Local, 12 May 2026', 'https://www.thelocal.de/20260512/will-germany-scrap-the-eight-hour-working-day'), ('Academycon, November 2026', 'https://academycon.de/en/ratgeber/weekly-working-hours-reform-eight-hour-day/')]),
    ('138 million', 'children were in child labour in 2024, 54 million of them in dangerous work. It was 246 million in 2000.', [('ILO and UNICEF, 11 June 2025', 'https://www.ilo.org/resource/other/2024-global-estimates-child-labour-figures')]),
]

# German phrase, English phrase, what happened between them. Both are checked against the texts.
LOST = [
    ('Zwischen gleichen Rechten entscheidet die Gewalt.', 'Between equal rights force decides.', 'Gewalt is force, but it’s also violence, and it’s the word in Staatsgewalt, the power of the state. All three turn up in the chapter that follows. The English had to pick one.'),
    ('Der Heißhunger nach Mehrarbeit', 'THE GREED FOR SURPLUS-LABOUR', 'Heißhunger is ravenous hunger, the kind an animal has. Greed is a fault of character, and Marx says in this very chapter that it doesn’t depend on whether the owner is good or bad. Later on the translators do write “were-wolf hunger”.'),
    ('müssen die Arbeiter ihre Köpfe zusammenrotten', 'the labourers must put their heads together', 'Zusammenrotten is what a mob does before a riot. In English they seem to be holding a meeting.'),
    ('daß in der Tat sein Sauger nicht losläßt', 'that in fact the vampire will not lose its hold on him', 'Here it’s the English that is stronger. Marx only wrote “his sucker”. The vampire is from the start of the chapter, and the translators bring it back for the end.'),
]

CSS = """
.wd { position: relative; display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(320px, 430px); gap: 0 48px; align-items: start; }
.wd-view { position: sticky; top: 64px; height: calc(100vh - 84px); min-height: 420px; } .wd-view canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
.wd-key { position: absolute; left: 0; bottom: 4px; margin: 0; padding: 0; list-style: none; display: flex; flex-wrap: wrap; gap: 4px 20px; font: 400 15px/1.3 var(--mono); color: #B9B09E; } .wd-key i { display: inline-block; width: 11px; height: 11px; margin-right: 8px; background: var(--wk) !important; }
.wd-step { min-height: 96vh; display: flex; flex-direction: column; justify-content: center; padding: 40px 0; box-sizing: border-box; } .wd-step:last-child { min-height: 110vh; }
.wd-step h2 { margin: 0 0 16px !important; font-size: clamp(26px, 2.5vw, 40px) !important; line-height: 1.08 !important; color: #F1E7D2 !important; } .wd-step p { margin: 0 0 14px; font-size: 18px; line-height: 1.58; color: #F1E7D2; }
.wd blockquote, .wd-lost blockquote { margin: 4px 0 18px; padding: 0 0 0 16px; border-left: 2px solid #FF3038; } .wd blockquote p { margin: 0 0 6px; color: #F1E7D2; } .wd blockquote a { font-size: 15px; color: #B9B09E; }
.wd .n { font-size: 15.5px; color: #B9B09E; } .wd b.r { font-weight: 400; color: #FF5A55; } .wd b.i { font-weight: 400; color: #FFFFFF; }
.wd-b { display: flex; flex-wrap: wrap; gap: 8px; margin: 2px 0 16px; } .wd button, .wd-read button, .wd-read select { font: 400 16px/1.25 var(--mono); color: #F1E7D2; background: #0D1012; border: 1px solid rgba(241,231,210,.42); min-height: 44px; padding: 8px 13px; cursor: pointer; } .wd button:hover, .wd-read button:hover, .wd [aria-pressed="true"], .wd-read [aria-pressed="true"] { background: #F1E7D2; color: #040607; }
.wd label { display: block; margin: 0 0 12px; font-size: 16px; color: #F1E7D2; } .wd label output { color: #FF5A55; } .wd input[type="range"] { display: block; width: 100%; height: 44px; margin: 0; accent-color: #FF3038; cursor: pointer; }
.wd-out { min-height: 3.2em; } .wd-w h3 { margin: 0; font: 400 21px/1.25 var(--mono); color: #FF5A55; } .wd-w > p:first-of-type { color: #B9B09E; font-size: 16px; margin-bottom: 12px; } .wd-ws { min-height: 21em; }
.wd-now { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 34px 40px; } .wd-now > div { border-top: 1px solid rgba(241,231,210,.3); padding-top: 14px; } .wd-now h3 { margin: 0 0 8px !important; font: 500 clamp(26px, 2.6vw, 40px)/1.05 var(--display, "Invariance Orbit", Monogrid, monospace) !important; color: #FF3038 !important; } .wd-now p { margin: 0 0 8px; font-size: 17px; line-height: 1.55; } .wd-now small { display: block; font-size: 14.5px; line-height: 1.5; color: #B9B09E; } .wd-now small a { color: inherit; }
.wd-lost > div { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr) minmax(0, 1.25fr); gap: 10px 36px; border-top: 1px solid rgba(241,231,210,.3); padding: 18px 0; } .wd-lost p { margin: 0; font-size: 17px; line-height: 1.55; } .wd-lost p:first-child { color: #F1E7D2; font-size: 20px; } .wd-lost p:nth-child(2) { color: #FF5A55; font-size: 20px; }
.wd-read { scroll-margin-top: 80px; } .wd-bar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 0 0 22px; } .wd-bar select { flex: 1; min-width: 220px; max-width: 420px; } .wd-rows h3 { margin: 34px 0 14px; font: 400 21px/1.3 var(--mono); color: #FF5A55; }
.wd-row { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 0 44px; padding: 8px 0; } .wd-row p { margin: 0 0 12px; font-size: 17px; line-height: 1.62; } .wd-row > div:last-child p { color: #CFC4AF; } .wd-rows.en .wd-row, .wd-rows.de .wd-row { grid-template-columns: minmax(0, 78ch); } .wd-rows.en .wd-row > div:last-child, .wd-rows.de .wd-row > div:first-child { display: none; } .wd-rows.de .wd-row > div:last-child p { color: #F1E7D2; }
.wd-txt p { max-width: 74ch; font-size: 17px; line-height: 1.6; }
@media (max-width: 980px) { .wd { grid-template-columns: minmax(0, 1fr); } .wd-view { top: 0; height: 47vh; min-height: 0; z-index: 2; background: rgb(11, 8, 6) !important; margin: 0 calc(var(--pad, 20px) * -1); } .wd-key { left: var(--pad, 20px); right: var(--pad, 20px); font-size: 14px; gap: 2px 14px; } .wd-step { min-height: 92vh; justify-content: flex-start; padding: 26px 0 40px; } .wd-step p { font-size: 17px; } .wd-now { grid-template-columns: minmax(0, 1fr); } .wd-lost > div { grid-template-columns: minmax(0, 1fr); } }
@media (min-width: 621px) and (max-width: 980px) { .wd-now { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 760px) { .wd-row { grid-template-columns: minmax(0, 1fr); border-top: 1px solid rgba(241,231,210,.18); padding-top: 14px; } }
"""


def build(page, dm, ABOUT_CSS, _v):
    en = align.paragraphs(EN_P); a = next(i for i, (p, t) in enumerate(en) if t.startswith('CHAPTER TEN')); b = next(i for i, (p, t) in enumerate(en) if i > a and t.startswith('[1]')); en = en[a:b]
    de = align.paragraphs(DE_P); a = next(i for i, (p, t) in enumerate(de) if t.startswith('ACHTES KAPITEL')) + 1; b = next(i for i, (p, t) in enumerate(de) if i > a and t.startswith('(35)')); de = de[a:b]
    clean = lambda t: re.sub(r'\s?\(\d{2,3}a?\)', '', t); de = [(p, clean(t)) for p, t in de]
    en = en[:max(i for i, (p, t) in enumerate(en) if 'Magna Charta' in t) + 1]                                  # what follows are tables and verses from the notes

    def quote(*parts):
        hit = [p for p, t in en if all(x in t for x in parts)]
        assert hit, ('not in chapter 10', parts)
        inner = lambda x: x.strip('“”').replace('“', '‘').replace('”', '’')                                 # quotation marks inside ours become single
        return '<blockquote><p>“' + ' … '.join(esc(inner(x)) for x in parts) + f'”</p><a href="{EN_P}#{hit[0]}">Read it in place</a></blockquote>'

    # ---- the whole chapter, side by side
    es = [i for i, (p, t) in enumerate(en) if re.search(r'SECTION \d:', t[:60])] + [len(en)]; ds = [i for i, (p, t) in enumerate(de) if re.match(r'[1-7]\. (Die Grenz|Der Heiß|Englische I|Tag- und|Der Kampf)', t)] + [len(de)]
    assert len(es) == len(ds) == 8, (es, ds); rows = []; np = 0
    for s in range(7):
        e, d = en[es[s] + 1:es[s + 1]], de[ds[s] + 1:ds[s + 1]]; out = []
        for I, J in align.align_work(e, d): out.append([[list(e[i]) for i in I], [list(d[j]) for j in J]]); np += 1
        rows.append(dict(en=SECT[s][0], de=SECT[s][1], rows=out))
    (ROOT / 'assets/capital').mkdir(exist_ok=True); (ROOT / 'assets/capital/10.json').write_text(json.dumps(rows, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    ent, det = ' '.join(t for p, t in en), ' '.join(t for p, t in de)
    for g, e, _ in LOST: assert g in det and e in ent, (g, e)
    words = sum(len(t.split()) for p, t in en)

    key = lambda *k: f' data-key="{esc(json.dumps(k), quote=True)}"'; R, I, D = '#FF3038', '#F1E7D2', '#4A4740'
    people = '<div class="wd-b" role="group" aria-label="Choose a witness">' + ''.join(f'<button type="button" data-who="{i}">{esc(n)}</button>' for i, n, *_ in PEOPLE) + '</div><div class="wd-ws" aria-live="polite">' + ''.join(
        f'<div class="wd-w" data-w="{i}" data-h="{h}" data-from="{"" if f is None else f}"><h3>{esc(n)}</h3><p>{esc(w)}</p>{quote(*q)}<p>{esc(t)}</p></div>' for i, n, w, h, f, q, t in PEOPLE) + '</div>'
    S = [
        ('dial', [('At work', R), ('The rest of the day', D)], 'How long is a day’s work?', f"""<p>A day is easy. It’s one turn of the earth, and here it is as a dial, midnight at the top. Each line of dots across the ring is three minutes. The white hand is the time where you are.</p>
          <p>A day’s work is harder. It has to be long enough to make what the worker lives on, and it has to stop before the worker drops. In between there’s a lot of room, and this chapter is about who gets to fill it.</p>
          <p><b class="r">The red part</b> is the day English factory law allowed when Marx was writing: six in the morning to six at night, meals included.</p>"""),
        ('line', [('Covers your keep', I), ('Work for the owner', R), ('Your own time', D)], 'A line from A to C', f"""<p>Marx draws the day as a line. Say it takes six hours to make what you live on. That’s A to B, and your wage covers it. Whatever comes after, B to C, goes to the owner.</p>
          <label>Hours in the day <output data-o="hours">12</output><input type="range" id="wd-hours" min="6" max="18" step="0.5" value="12"></label>
          <div class="wd-b" role="group" aria-label="Marx’s three days"><button type="button" data-h="7">7 hours</button><button type="button" data-h="9">9</button><button type="button" data-h="12">12</button></div>
          <p class="wd-out" id="wd-rate" aria-live="polite">6 hours for you, 6 for the owner. Marx calls that a rate of surplus value of 100%.</p><p class="n">The six hours are his example. The real figure depends on the time and the place.</p>"""),
        ('tug', [('Covers your keep', I), ('Fought over', R), ('Your own time', D)], 'Right against right', f"""<p>The owner has bought a day and wants all of it. Then the worker, who has hardly said a word in nine chapters, starts to talk.</p>{quote('You pay me for one day’s labour-power, whilst you use that of 3 days.')}
          <p>He isn’t asking for pity. He sold something, and it’s being used up faster than he’s paid for it. By the rules of buying and selling both of them are right, so the rules can’t settle where the line ends.</p>{quote('Between equal rights force decides.')}"""),
        ('estate', [('For himself', I), ('For the lord', R)], 'On the boyar’s land', f"""<p>There was a place where anyone could see the line. In the Danube principalities, now Romania, peasants worked some days on their own land and other days on the lord’s. Nobody could mix them up.</p>
          <p>The law said twelve days a year for the lord. It then described each “day” as a job nobody could finish in twenty-four hours.</p>{quote('“The 12 corvée days of the ‘Règlement organique’ cried a Boyard drunk with victory, amount to 365 days in the year.”')}"""),
        ('mix', [('For himself', I), ('For the owner', R)], 'In the mill you can’t see it', f"""<p>Now take a factory week, six days of twelve hours. Marx splits it the same way, 36 hours for the worker and 36 for the owner. It’s all still there. You just can’t point to it any more, because every minute has some of both.</p>{quote('the labourer in every minute works 30 seconds for himself, and 30 for the capitalist')}
          <p>The wage makes it look as if all of the day had been paid.</p>"""),
        ('steal', [('Legal hours', I), ('Taken', R), ('Meals', D)], 'Stealing minutes', f"""<p>By 1850 the law said when the mills had to stop, so the owners went after the edges. The factory inspectors wrote down how it was done. Start the engine fifteen minutes early. Stop it fifteen late. Take five off each end of breakfast and ten off each end of dinner.</p>
          <p>That’s an hour a day and forty minutes on Saturday. The hands had a name for it.</p>{quote('nibbling and cribbling at meal-times')}<p class="n">Each dot is a minute. The report doesn’t give the hours of the meals, so breakfast is drawn at eight and dinner at one.</p>"""),
        ('year', [('Taken in a year', R)], 'Twenty-seven days', f"""<p>It comes to 5 hours and 40 minutes a week. Over fifty weeks the inspectors made that 27 working days a year.</p>{quote('to work only ten minutes in the day over-time, you put one thousand a year in my pocket.')}<p>A mill owner said that to one of them, quite openly. If he was caught, the fine was usually smaller than the gain.</p>"""),
        ('people', [('At work', R), ('The rest of the day', D)], 'The witnesses', f"""<p>Then Marx leaves the mills for the trades that had no law at all, and lets people speak. Most of these are children who talked to government commissioners. When somebody worked longer than a day, the ring has to go round again.</p>{people}"""),
        ('life', [('Years at the forge', R), ('Years lost', D)], 'Dead at 37', f"""<p>A doctor compared the blacksmiths of Marylebone with other men. Nobody was stronger, he wrote, and in moderation it was one of the healthiest trades there was. Each column here is a year of a man’s life, and its height is the work he did in it.</p>
          <p>Made to do a quarter more every day, he did more in total for a while.</p>{quote('producing for a limited time a fourth more work, he dies at 37 for 50.')}{quote('Capital cares nothing for the length of life of labour-power.')}"""),
        ('night', [('At the furnace', R), ('Off shift', '#8C8474')], 'The furnace doesn’t sleep', f"""<p>A furnace that goes cold costs money, so the steelworks ran all night with two crews. One came off as the other went on, and the next week they changed over. Boys worked the night turn as well.</p>
          <p>Commissioners asked the firms what would happen if boys under eighteen were kept off it. Mr Ellis of John Brown & Co. in Sheffield answered:</p>{quote('Our objections to not allowing boys under 18 to work at night, would be on account of the increase of expense, but this is the only reason.')}"""),
        ('laws', [('Hours of work', R), ('The rest of the day', D)], 'First the law made it longer', f"""<p>For four hundred years Parliament passed laws about the working day, and they were there to stretch it. People who could live on four days’ wages took the rest of the week off, and that had to be stopped.</p>
          <p>In 1770 one writer wanted the poor locked up in a “House of Terror” and worked twelve hours a day. In 1833 Parliament limited factory children of 13 to 18 to twelve hours, and the owners said it would ruin England.</p>{quote('The “House of Terror” for paupers of which the capitalistic soul of 1770 only dreamed, was realised a few years later')}
          <p class="n">1496: the summer day by statute, less three hours for meals. 1833: ages 13 to 18. 1847 and 1850: women and the young, on a weekday. 1866: what the International asked for.</p>"""),
        ('shreds', [('Working', R), ('Kept waiting', '#8C8474')], 'Ten hours, in shreds', f"""<p>In 1848 the ten-hour day became law. The mills found a way round it. They kept the doors open for fifteen hours and called people in for half an hour here and an hour there, a different pattern for everybody.</p>{quote('hounding him hither and thither, in scattered shreds of time')}
          <p>Every row is one person. Three of these thirty-six have been kept over ten hours. An inspector had to spot them. Tap a row to count it.</p><p class="wd-out" id="wd-row" aria-live="polite">No row chosen yet.</p><div class="wd-b"><button type="button" id="wd-show" aria-pressed="false">Show the three</button></div><p class="n">The pattern is made up. The fifteen hours, the shreds and the inspectors’ complaint are in the text.</p>"""),
        ('clock', [('Working', R), ('Meals', D)], 'One clock for everybody', f"""<p>There were angry meetings all over Lancashire and Yorkshire, and in August 1850 Parliament gave way. On paper the workers lost half an hour a day, because ten hours became ten and a half. But now everyone started at six, ate at the same time and stopped at six.</p>
          <p>Shreds were finished. If someone was still at a machine at seven in the evening, that was all the proof anybody needed.</p>{quote('The creation of a normal working-day is, therefore, the product of a protracted civil war, more or less dissembled, between the capitalist class and the working-class.')}"""),
        ('eight', [('Work', R), ('Everything else', I)], 'Eight', f"""<p>In the summer of 1866 a workers’ congress in Baltimore called for eight hours, right after the war that ended slavery. The International, meeting in Geneva, asked for the same.</p>{quote('Labour cannot emancipate itself in the white skin where in the black it is branded.')}
          <p>Marx thought more of this than of any list of rights. A short day fixed by law tells you when the time you’ve sold is over.</p>{quote('and when his own begins')}"""),
        ('dead', [('About 172 people', R)], 'What it does now', """<p>In 2016 long hours killed about 745,000 people through strokes and heart disease. That’s the estimate of the World Health Organization and the International Labour Organization, for people who’d worked 55 hours a week or more. That was 29% more than in 2000.</p>
          <p>There are 4,320 dots here, the same ones that made the day. Each stands for about 172 people.</p><p class="n"><a href="https://www.who.int/news/item/17-05-2021-long-working-hours-increasing-deaths-from-heart-disease-and-stroke-who-ilo">WHO and ILO, 17 May 2021</a></p>"""),
        ('yours', [('At work', R), ('Unpaid', '#FFFFFF'), ('Getting there and back', '#8C8474'), ('Your own', D)], 'Your day', """<p>Put your own on the dial.</p><label>I start at <output data-o="start">09:00</output><input type="range" id="wd-start" min="0" max="23.75" step="0.25" value="9"></label><label>and stop at <output data-o="end">17:30</output><input type="range" id="wd-end" min="0" max="23.75" step="0.25" value="17.5"></label>
          <label>Minutes a day nobody pays me for <output data-o="un">20</output><input type="range" id="wd-un" min="0" max="180" step="5" value="20"></label><label>Minutes there and back <output data-o="way">60</output><input type="range" id="wd-way" min="0" max="240" step="5" value="60"></label>
          <p class="wd-out" id="wd-you" aria-live="polite"></p><p class="n">This uses the inspectors’ sum: five days a week, fifty weeks a year. Nothing you put in leaves this page.</p>"""),
    ]
    steps = ''.join(f'<section class="wd-step" id="s-{i}" data-s="{i}"{key(*k)}><h2>{t}</h2>{h}</section>' for i, k, t, h in S)
    now = ''.join(f'<div><h3>{esc(n)}</h3><p>{esc(t)}</p><small>' + '; '.join(f'<a href="{u}">{esc(s)}</a>' for s, u in src) + '</small></div>' for n, t, src in NOW)
    lost = ''.join(f'<div><p lang="de">{esc(g)}</p><p>{esc(e if not e.isupper() else e.capitalize())}</p><p>{esc(t)}</p></div>' for g, e, t in LOST)
    opts = ''.join(f'<option value="{i}">{i + 1}. {esc(e)}</option>' for i, (e, d) in enumerate(SECT))
    body = f"""<div class="dk-main">
  <section class="dk-hero ab-wrap"><p class="dk-kick" style="color: #F2C14E">{dm('#F2C14E')}Capital in motion · Chapter 10{dm('#F2C14E')}</p><h1 class="dk-h1">The working day</h1>
    <p class="dk-lede">This is the chapter where Marx puts down the arithmetic and lets a nine-year-old speak. Scroll, and one day of 1,440 minutes will follow the argument. The whole chapter is underneath, German beside English.</p>
    <p><a class="dk-btn alt" href="#read">Go straight to the text →</a></p></section>
  <section class="dk-sec ab-wrap"><div class="wd" id="wd"><div class="wd-view"><canvas id="wd-cv" role="img" aria-label="Dots that make up a day and rearrange as you read. Each step describes what they show."></canvas><ul class="wd-key" id="wd-key" aria-hidden="true"></ul></div><div class="wd-steps">{steps}</div></div></section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>The same fight now</h2></div><div class="wd-now">{now}</div></section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>What happened in translation</h2></div><div class="wd-lost">{lost}</div></section>
  <section class="dk-sec ab-wrap wd-read" id="read" data-src="/assets/capital/10.json?v={_v('assets/capital/10.json')}"><div class="dk-sh"><h2>The whole chapter</h2></div>
    <div class="wd-bar"><select id="wd-sec" aria-label="Section">{opts}</select><button type="button" data-lang="both" aria-pressed="true">Both</button><button type="button" data-lang="en" aria-pressed="false">English</button><button type="button" data-lang="de" aria-pressed="false">Deutsch</button></div>
    <div class="wd-rows" id="wd-rows"><p>The text loads when you get here. You can also read it <a href="{EN_P}#{en[0][0]}">in English</a> or <a href="{DE_P}#{de[0][0]}">in German</a> in the archive.</p></div></section>
  <section class="dk-sec ab-wrap"><div class="dk-sh"><h2>About this version</h2></div><div class="wd-txt">
    <p>In German this is chapter 8. The English edition of 1887 numbers the chapters differently. The translation is that one, by Samuel Moore and Edward Aveling, and every quotation on this page is checked against it word for word when the page is made. Marx’s own notes, more than 160 of them, are in <a href="{EN_P}#{en[0][0]}">the archive’s copy</a>.</p>
    <p>The hours come from the chapter. Where Marx doesn’t say when somebody started, the ring counts from zero and shows no clock. The figures for today come from the sources beside them and were looked up in December 2026.</p>
    <p>To go on: <a href="/models/working-day/">the two ways to get more out of a day</a>, <a href="/calculators/">what your own day is worth</a>, and <a href="/spectre/strikes/">who’s on strike</a>.</p></div></section>
</div>"""
    out = page('The working day · Capital, chapter 10 · TIA', 'Chapter 10 of Marx’s Capital in moving pictures: the boyar’s land, the stolen minutes, the witnesses, the fight for the ten-hour day, and the same fight now. With the whole chapter in English and German.', '/capital/the-working-day/', body, css=ABOUT_CSS + CSS, script=False, active='Archive', scripts=f'<script src="/assets/capital-day.js?v={_v("assets/capital-day.js")}" defer></script>\n')
    d = ROOT / 'capital/the-working-day'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8'); return len(S), np, words
