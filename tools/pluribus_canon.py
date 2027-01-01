"""The questions people ask first, and where the archive answers them best. Each answer is a sentence or two in the archive,
found again by its opening words every time the index is built (build_librarian.main), so nothing here is ever quoted from
this file: if the words aren't in the text, the answer is left out and the build says so.
(pattern, [(a word from the author's name, a word from the title or '', opening words, how many sentences)])"""
CANON = [
    (r'\b(what|define|meaning).{0,24}\b(social )?class(es)?\b(?! (struggle|war|conscious))', [('Lenin', '', 'Classes are large groups of people', 1), ('Bordiga', 'Party and Class', 'The class presupposes the party', 1)]),
    (r'\bclass (struggle|war)\b', [('Marx', 'Manifesto', 'The history of all hitherto existing', 1), ('Lenin', 'State and Revolution', 'Only he is a Marxist who extends the recognition', 1)]),
    (r'\b(what is|what’s|why .{0,20}) ?money\b', [('Marx', 'Capital, Volume I', 'Money is a crystal formed of necessity', 1), ('Marx', 'Volume 3', 'The extent of the power of money is the extent of my power', 1)]),
    (r'\b(what is|what’s|why|need|role of).{0,24}\b(the|a|class|communist|vanguard) party\b', [('Bordiga', 'Party and Class', 'A party lives when there is the existence of a doctrine', 2), ('Marx', 'Manifesto', 'The Communists do not form a separate party', 2), ('Bordiga', 'Party and Class', 'The class presupposes the party', 1)]),
    (r'\b(what is|what’s|what does|define|explain)\b.{0,16}\bcommunis[mt]\b', [('Marx', 'Volume 5', 'Communism is for us not a state of affairs', 2), ('Marx', 'Volume 6', 'Communism is the doctrine of the conditions of the liberation', 1), ('Marx', 'Volume 3', 'Communism is the riddle of history solved', 1)]),
    (r'\bwhat is (economic |labou?r |exchange )?value\b|\blabou?r theory of value\b', [('Marx', 'Capital, Volume I', 'We see then that that which determines the magnitude of the value', 1), ('Marx', 'Capital, Volume I', 'The labour time socially necessary is that required', 1)]),
    (r'\b(what is|what’s) (a |the )?commodit(y|ies)\b', [('Marx', 'Capital, Volume I', 'A commodity is, in the first place, an object outside us', 1), ('Marx', 'Capital, Volume I', 'A commodity appears, at first sight', 2)]),
    (r'\b(what is|what’s) capital(ism)?\b', [('Marx', 'Capital, Volume I', 'Capital is dead labour', 1), ('Marx', 'Capital, Volume III', 'But capital is not a thing', 2)]),
    (r'\bdictatorship of the proletariat\b', [('Marx', 'Critique of the Gotha', 'Between capitalist and communist society', 2), ('Lenin', 'Proletarian Revolution', 'The revolutionary dictatorship of the proletariat is rule won', 1), ('Bordiga', '', 'The dictatorship of the proletariat will therefore', 1)]),
    (r'\b(what is|is|does|about|why).{0,20}\bdemocra(cy|tic)\b', [('Lenin', 'State and Revolution', 'A democratic republic is the best possible political shell', 1), ('Bordiga', 'Democratic Principle', 'In its statements of principle, Marxist communism presents itself', 1)]),
    (r'\bimperialis[mt]\b', [('Lenin', 'Imperialism', 'If it were necessary to give the briefest possible definition', 1), ('Lenin', 'Imperialism', 'Imperialism is capitalism at that stage', 1), ('Luxemburg', '', 'Imperialism is not the creation of any one', 1)]),
    (r'\b(anti-?)fascis[mt]\b', [('Bordiga', 'Interview', 'Fascism was considered by us a great misfortune', 1), ('Bordiga', '6t', 'For instance, in Italy, can it be said that Fascism', 2)]),
    (r'\bfascis[mt]\b', [('Bordiga', 'Report on Fascism', 'We believe that the genesis of Fascism', 3), ('Bordiga', '', 'Certainly not, fascism is something more than that', 1), ('Bordiga', 'Interview', 'Fascism was considered by us a great misfortune', 1)]),
    (r'\bsocialism in (one|a single) country\b', [('Internationalist', 'Dialogue with Stalin', 'Basically, this includes the confession', 1), ('Bordiga', '', 'Along with Stalin', 1)]),
    (r'\b(russian|october|bolshevik) revolution\b.{0,30}\b(fail\w*|die|died|wrong|defeat\w*|lose|lost|end)\b|\bwhy did .{0,24}(russian|october|bolshevik) revolution', [('Internationalist', '', 'In Lenin’s time the historical alternative was as follows', 1), ('Gorter', '', 'As happened formerly in France, the Russian revolution', 1), ('Damen', '', 'In addition, thanks to the Stalinist counter-revolution', 1)]),
    (r'\b(ussr|soviet union|soviet russia|stalin’?s russia|stalinis[mt])\b', [('Internationalist', 'Dialogue with Stalin', 'Basically, this includes the confession', 1), ('Damen', '', 'In addition, thanks to the Stalinist counter-revolution', 1), ('Internationalist', '', 'In Lenin’s time the historical alternative was as follows', 1)]),
    (r'\b(china|chinese|maois[mt])\b', [('Internationalist', 'China', 'Chinese revisionism rises from the desperate effort', 1)]),
    (r'\b(what is|what’s|define) (the )?state\b|\bstate for\b', [('Lenin', 'State and Revolution', 'The state is a product and a manifestation of the irreconcilability', 2), ('Lenin', 'State and Revolution', 'According to Marx, the state is an organ of class rule', 1)]),
    (r'\bhistorical materialism\b|\bbase and superstructure\b', [('Marx', 'Volume 29', 'The mode of production of material life conditions', 2), ('Lenin', 'Karl Marx', 'It is not the consciousness of men that determines their being', 1)]),
    (r'\bideolog(y|ies|ical)\b', [('Marx', 'Volume 50', 'Ideology is a process accomplished', 2), ('Marx', 'Volume 5', 'The ideas of the ruling class are in every epoch', 1)]),
    (r'\b(nations?|nationalis[mt]|patriot\w*|my country|countries)\b', [('Marx', 'Manifesto', 'The working men have no country', 2), ('Lenin', '1915', 'The words in the Communist Manifesto that', 2)]),
    (r'\bcollaps\w*\b|\bcapitalism.{0,14}\b(end|ending|dying|last)\b|\blate capitalism\b', [('Marx', 'Capital, Volume III', 'The real barrier of capitalist production', 1), ('Marx', 'Capital, Volume I', 'Centralisation of the means of production and socialisation of labour', 3), ('Marx', 'Capital, Volume III', 'The last cause of all real crises', 1)]),
    (r'\b(crisis|crises|recessions?)\b', [('Marx', 'Capital, Volume III', 'The last cause of all real crises', 1), ('Marx', 'Manifesto', 'In these crises there breaks out an epidemic', 1)]),
    (r'\b(what is|who (is|are)|what’s) (the )?(proletaria\w+|working class)\b', [('Marx', 'Volume 6', 'The proletariat is that class in society which lives entirely', 1), ('Marx', 'Volume 6', 'By proletariat, the class of modern wage', 1)]),
    (r'\bbourgeois(ie)?\b', [('Marx', 'Volume 6', 'By bourgeoisie is meant the class', 1), ('Marx', 'Manifesto', 'The bourgeoisie, historically, has played', 1)]),
    (r'\blabou?r[- ]power\b', [('Marx', 'Capital, Volume I', 'By labour-power or capacity for labour', 1)]),
    (r'\bprimitive accumulation\b', [('Marx', 'Capital, Volume I', 'The so-called primitive accumulation, therefore, is nothing else', 1)]),
    (r'\borganic centralism\b', [('Bordiga', 'Lyon', 'The communist parties must achieve an organic centralism', 1), ('Bordiga', 'Communist Organization', 'To define it briefly', 1)]),
    (r'\bopportunis[mt]\b', [('Internationalist', '', 'Opportunism pursued its disastrous course', 1), ('Lenin', '', 'Opportunism means sacrificing', 1)]),
    (r'\bphilosoph(y|ers|ical)\b', [('Marx', 'Volume 5#theses', 'The philosophers have only interpreted the world', 1)]),
    (r'\b(trade |labou?r )?unions?\b', [('Marx', 'Volume 20', 'Instead of the conservative motto', 1)]),
    (r'\banarchis[mt]s?\b|\bauthorit(y|arian)\b', [('Marx', 'Volume 23', 'A revolution is certainly the most authoritarian thing', 1)]),
    (r'\balienat\w*|\bestrange\w*', [('Marx', 'Volume 3', 'First, the fact that labor is external', 1), ('Marx', 'Volume 3', 'The worker therefore only feels himself outside', 2)]),
    (r'\b(what is|does|true) .{0,12}freedom\b', [('Marx', 'Capital, Volume III', 'In fact, the realm of freedom does not commence', 1), ('Engels', 'Anti-D', 'Freedom does not consist in an imaginary', 1), ('Lenin', 'State and Revolution', 'So long as the state exists there is no freedom', 1)]),
    (r'\bwho (was|is) (rosa )?luxemburg\b', [('Lenin', '', 'But in spite of her mistakes she was', 1), ('Zetkin', '', 'Rosa Luxemburg was', 1)]),
    (r'\bkautsky\b', [('Lenin', 'Proletarian Revolution', 'By so “interpreting” the concept', 1), ('Lenin', 'Proletarian Revolution', 'Kautsky takes from Marxism what is acceptable', 1)]),
    (r'\bsurplus[- ]value\b', [('Marx', 'Capital, Volume I', 'This increment or excess over the original value', 1), ('Marx', 'Volume 35', 'He creates surplus-value which', 1)]),
    (r'\bwhat (is|are|was) (a |the )?(world |proletarian |communist )?revolutions?\b', [('Marx', 'Volume 10', 'Revolutions are the locomotives of history', 1), ('Marx', 'Volume 3', 'Every revolution dissolves the old', 2), ('Marx', 'Volume 23', 'A revolution is certainly the most authoritarian thing', 1)]),
    (r'\b(what is|what’s|define) socialism\b', [('Lenin', 'State and Revolution', 'What is usually called socialism', 1), ('Lenin', 'State and Revolution', 'And so, in the first phase of communist society', 1), ('Marx', 'Volume 10', 'This socialism is the declaration of the permanence', 1)]),
    (r'\bexploit\w*\b', [('Marx', 'Capital, Volume I', 'The rate of surplus-value is therefore an exact expression', 1), ('Marx', 'Manifesto', 'In proportion as the exploitation of one individual', 1)]),
    (r'\bwhat is love\b|\blove\b.{0,20}\?', [('Marx', 'Volume 3', 'If you love without evoking love', 1)]),
    (r'\b(leaders?|great m[ae]n|heroes|influencers?)\b', [('Marx', 'Volume 11', 'Men make their own history', 1)]),
    (r'\b(world war|ww3|war)\b', [('Luxemburg', 'Crisis', 'Friedrich Engels once said', 1), ('Lenin', '', 'The conversion of the present imperialist war into a civil war', 1), ('Lenin', '', 'Capitalist society is and has always been horror without end', 1)]),
    (r'\bwho owns\b|\bprivate property\b|\bmy (house|toothbrush|stuff|phone)\b', [('Marx', 'Manifesto', 'You are horrified at our intending to do away with private property', 2), ('Marx', 'Manifesto', 'Communism deprives no man of the power', 1)]),
    (r'\bstalin\b.{0,30}\b(marxist|communist|right|wrong|good|bad)\b|\b(was|is) stalin\b', [('Internationalist', 'Dialogue with Stalin', 'Basically, this includes the confession', 1), ('Damen', '', 'In addition, thanks to the Stalinist counter-revolution', 1)]),
    (r'\blassalle\b', [('Marx', '', 'Lassalle, in opposition to the Communist Manifesto', 1)]),
    (r'\bequal(ity|s)?\b', [('Marx', 'Gotha', 'It is, therefore, a right of inequality', 1), ('Marx', 'Gotha', 'In a higher phase of communist society', 1)]),
    (r'\b(human )?rights\b', [('Marx', 'Volume 3', 'None of the so-called rights of man', 1)]),
    (r'\bfamily\b', [('Marx', 'Manifesto', 'On what foundation is the present family', 2)]),
    (r'\bart(ists?)?\b', [('Marx', 'Volume 5', 'The exclusive concentration of artistic talent', 1), ('Marx', 'Volume 3', 'The forming of the five senses', 1)]),
]


def resolve(works, chunks, clean=None):
    """[[pattern, [[passage, the words], ...]], ...] and the openings that weren't found"""
    import re
    low = lambda s: s.lower().replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    strip = lambda s: re.sub(r'  +', ' ', re.sub(r'\s*\[\d+\]', '', s).replace('_', ' '))
    texts = [low(strip(c[3])) for c in chunks]
    out, lost = [], []
    for pat, rows in CANON:
        got = []
        for who, title, start, k in rows:
            s0 = low(start); title, _, head = title.partition('#'); tt = re.compile(re.escape(low(title)) + r'(?![\dI])', re.I)
            for ci, t in enumerate(texts):
                w = works[chunks[ci][0]]
                if s0 not in t or who.lower() not in w['author'].lower() or not tt.search(low(w['title'])) or head not in chunks[ci][2].lower():
                    continue
                full = re.split(r' — \d+ — |\s*\|\|[IVXL]+\||\s*\[Engels, ', strip(chunks[ci][3])[low(strip(chunks[ci][3])).index(s0):])[0]; i = low(full).index(s0); parts = re.split(r'(?<=[.!?][”"’)])\s+(?=[“"‘(]?[A-Z])|(?<=[.!?])\s+(?=[“"‘(]?[A-Z])', full[i:])
                said = ' '.join(parts[:k]).strip()
                if 5 <= len(said.split()) <= 130 and re.search(r'[.!?][”"’)]?$', said):
                    got.append([ci, said]); break
            else:
                lost.append(f'{who}: {start}')
        seen, keep = set(), []
        for ci, s in got:
            if s not in seen:
                seen.add(s); keep.append([ci, s])
        if keep:
            out.append([pat, keep])
    return out, lost


if __name__ == '__main__':
    import pickle
    w, c = pickle.load(open('/tmp/corp.pkl', 'rb')); o, l = resolve(w, c)
    for p, r in o:
        print('\n##', p[:60])
        for ci, s in r:
            print('  ', w[c[ci][0]]['author'][:16], '/', c[ci][2][:24], '/', w[c[ci][0]]['title'][:24], '|', s[:330])
    print('\nLOST', len(l)); print('\n'.join(l))
