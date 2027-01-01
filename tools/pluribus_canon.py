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
    (r'\bequal(ity|s)?\b', [('Marx', 'Volume 24', 'It is, therefore, a right of inequality', 1), ('Marx', 'Gotha', 'In a higher phase of communist society', 1)]),
    (r'\b(human )?rights\b', [('Marx', 'Volume 3', 'None of the so-called rights of man', 1)]),
    (r'\bfamily\b', [('Marx', 'Manifesto', 'On what foundation is the present family', 2)]),
    (r'\bart(ists?)?\b', [('Marx', 'Volume 5', 'The exclusive concentration of artistic talent', 1), ('Marx', 'Volume 3', 'The forming of the five senses', 1)]),
    # more of what people ask, in the plain words they ask it in
    (r'\bparliament\w*\b', [('Lenin', 'State and Revolution', 'To decide once every few years', 1)]),
    (r'\b(how|can|will|when) (do |can |could |will |would )?(we|the left|the working class) (ever )?(win|unite|organi[sz]e)\b|\bhow do (we|you) (start|make) a revolution\b', [('Marx', 'Volume 6', 'The proletarians have nothing to lose but their chains', 3)]),
    (r'\bhuman nature\b|\b(greedy?|selfish\w*)\b', [('Marx', 'Volume 5#theses', 'In its reality it is the ensemble of the social relations', 1), ('Goldman', '', 'Poor human nature, what horrible crimes', 1)]),
    (r'\b(climate|global warming|environment|nature|planet|pollution)\b', [('Engels|Marx', 'Volume 25', 'Let us not, however, flatter ourselves overmuch', 2), ('Marx', 'Capital, Volume III', 'Even a whole society, a nation', 2)]),
    (r'\b(ai|artificial intelligence|robots?|automation|chatgpt|technology|machines?)\b', [('Marx', 'Capital, Volume I', 'The instrument of labour, when it takes the form of a machine', 1), ('Marx', 'Capital, Volume I', 'John Stuart Mill says', 2)]),
    (r'\b(why|hate).{0,16}\bmondays?\b|\bworkaholics?\b|\bwork[- ]life balance\b', [('Marx', 'Volume 3', 'Its alien character emerges clearly', 1)]),
    (r'\b(am i|i’m|i am|are you) (so )?(ugly|hot|pretty|beautiful|attractive)\b|\bbuy (love|happiness|friends)\b|\bmoney\b.{0,20}\bhappiness\b', [('Marx', 'Volume 3', 'I am ugly, but I can buy', 2), ('Marx', 'Volume 3', 'The extent of the power of money is the extent of my power', 1)]),
    (r'\bhapp(y|iness)\b', [('Marx', 'Volume 3', 'The abolition of religion as the illusory happiness', 1)]),
    (r'\b(education|schools?|teachers?|university|college)\b', [('Marx', 'Volume 5#theses', 'The materialist doctrine concerning the changing of circumstances', 1)]),
    (r'\b(slavery|slaves?|coloniali[sz]\w*)\b', [('Marx', 'Volume 6', 'Direct slavery is just as much the pivot', 2), ('Marx', 'Capital, Volume I', 'The discovery of gold and silver in America', 1)]),
    (r'\b(press|media|news(papers?)?|journalis\w+|social media|free speech|censor\w*)\b', [('Lenin', '', 'In reality it is not freedom of the press', 1)]),
    (r'\b(laws?(?! of)|legal|justice|courts?|judges?)\b', [('Marx', 'Manifesto', 'Your very ideas are but the outgrowth', 1)]),
    (r'\b(moral(s|ity)?|ethic(s|al)?|immoral|good and evil)\b', [('Marx', 'Volume 5', 'The communists do not preach morality at all', 2), ('Lenin', '', 'We say that our morality is entirely subordinated', 1)]),
    (r'\b(under|in|after) communism\b|\bwhat would .{0,30}(communis[mt]|revolution)\b|\bfuture society\b|\butopia\w*\b', [('Marx', 'Gotha', 'In a higher phase of communist society', 1), ('Engels', 'Utopian', 'State interference in social relations becomes', 1)]),
    (r'\btax(es|ation)?\b', [('Marx', 'Volume 11', 'Strong government and heavy taxes', 1)]),
    (r'\b(middle class|petty bourgeois\w*|small business(es)?)\b', [('Marx', 'Manifesto', 'The lower strata of the middle class', 1)]),
    (r'\b(vot(e|ing)|elections?)\b', [('Engels', 'Origin', 'Universal suffrage is the gauge of the maturity', 2), ('Lenin', 'State and Revolution', 'To decide once every few years', 1)]),
    (r'\b(theory|theoretical|why read|should i read)\b', [('Lenin', 'What Is to Be Done', 'Without revolutionary theory there can be no', 1), ('Marx', 'Volume 35', 'There is no royal road to science', 1)]),
    (r'\bhistory\b', [('Marx', 'Volume 11', 'Men make their own history', 2), ('Marx', 'Manifesto', 'The history of all hitherto existing', 1)]),
    (r'\b(save money|saving|consumeris[mt]|growth)\b', [('Marx', 'Capital, Volume I', 'Accumulate, accumulate', 2)]),
    (r'\b(sleep\w*|tired|no time|overtime|working hours|four[- ]day week|long hours)\b', [('Marx', 'Capital, Volume I', 'It usurps the time for growth', 2), ('Marx', 'Volume 6', 'Time is everything, man is nothing', 1)]),
    (r'\b(interest|investing|investors?)\b', [('Marx', 'Capital, Volume I', 'M—M′, money which begets money', 1)]),
    (r'\bdialectic\w*\b', [('Marx', 'Capital, Volume I', 'In its rational form it is a scandal', 1), ('Lenin', '', 'The splitting of a single whole', 1)]),
    (r'\bd(ü|ue|u)hring\b', [('Marx', 'Volume 25', 'Such utter nonsense can only be explained', 1)]),
    (r'\b(peasants?|farmers?)\b', [('Marx', 'Volume 11', 'Thus the great mass of the French nation', 1)]),
]


# When a question has nothing to do with the books, Pluribus says something itself. The page marks it as its own, never as a quotation.
# (pattern, [lines]); the last is for everything else. KIND comes before all of it: nothing is funny there, and no writer is asked.
KIND = r'\b(suicid\w*|kill(ing)? myself|end (it all|my life)|want to die|wanna die|don.?t want to (live|be here|be alive)|(no|any) reason to live|point (of|in) (living|going on)|hate myself|i.?m (so |really )?depressed|self.?harm\w*|hurt(ing)? myself|cut(ting)? myself)\b'
PLAIN = r'\b(cancer|diagnos\w*|symptoms?|pregnan\w*|abortion|miscarr\w*|diet(s|ing)?|lose weight|calories|anorexi\w*|bulimi\w*|overdos\w*|medic(ine|ation)|rape[dsr]?|abus(e|ed|ive)|nobody (likes|loves) me|no friends)\b'
GRIEF = r'\b(my|our) [\w ]{2,24} (just |has |have |is |was )?(died|dying|dead|passed away|been killed)\b|\bfuneral\b|\bgrie(f|ving)\b'
NEVER = r'\b(make|build|get|buy|assemble) .{0,16}\b(bombs?|explosives?|guns?|weapons?|poison|molotov\w*)\b'
QUIPS = [
    (r'\bcan i trust you\b|\bare you (lying|sure|right)\b|\bdo you (lie|make things up)\b', ['No. That’s why every quote has a link.']),
    (r'\b(immutable|invarian(t|ce)) ?(programme|program|doctrine)?\b', ['Written once. No updates scheduled.']),
    (r'\b(tik ?tok|instagram|twitter|youtube|netflix|reddit|twitch|podcasts?)\b', ['Forty seconds isn’t long enough to disagree with anybody properly.']),
    (r'\bwhy is the sky blue\b', ['So far nobody’s managed to charge for it. Give them time.']),
    (r'\bfavou?rite\b|\bwhat colou?r\b', ['Red. Did you need to ask?']),
    (r'^\W*(hi|hello|hey|yo|sup|good (morning|evening|afternoon)|howdy|greetings)\b.{0,20}$', ['Hello. I’ve got 408 works in here and not one of them does small talk. Tell me about your job.', 'Hello. Skip the weather, what’s your boss done now?']),
    (r'\bhow are you\b|\bhow’?s it going\b', ['I work all day, I don’t own the server, and nobody asks how I am. So, like you.']),
    (r'\b(tell me a|know any|a) jokes?\b|\bbe funny\b', ['A fair day’s wage for a fair day’s work.', 'A capitalist, a landlord and a worker walk into a bar. The worker pays.']),
    (r'\b(are you|you’?re) (alive|real|conscious|sentient|human|a robot|a bot|an ai)\b', ['I’m dead labour, like the rest of the machinery.']),
    (r'\b(who|what) (are|made|built|created) you\b|\bwhat is pluribus\b', ['An archive that talks back. The opinions belong to the people I quote, and most of them are dead.']),
    (r'\bare you (a )?(communist|marxist|left ?wing|political|biased)\b', ['I’m 408 works in a trench coat. Guess how the vote went.']),
    (r'\b(do|will|would|can|could) you (love|marry|date|kiss|like) me\b|\bi love you\b', ['I run on your device, I’m always available and I never get paid. You should want better for both of us.']),
    (r'\bshould i (have|get|want) (a )?(kids?|child(ren)?|bab(y|ies))\b', ['Capital would love you to. Somebody has to turn up for work in 2045. What you’d like is another question, and it isn’t in here.']),
    (r'\bshould i (get married|marry|propose)\b', ['Engels spent a whole book on marriage. Maybe don’t read it out at the reception.']),
    (r'\bshould i (quit|leave) (my job|work)\b|\bhow (do|can) i quit\b', ['They’ll have somebody else in your chair by Monday. That’s the trick of it. Take the others with you.']),
    (r'\b(pizza|burgers?|tacos?|sushi|pineapple|ketchup|recipe|restaurant|what should i (eat|cook|have for))\b', ['They wrote thousands of pages about bread and never once about toppings. You’re on your own.', 'I can tell you who baked it, who owned the oven, and which of them ate better.']),
    (r'\b(coffee|beer|wine)\b', ['Somebody grew it for pennies so you could stay awake to make money for somebody else. Cheers.']),
    (r'\b(cats?|dogs?|puppy|kittens?|pets?)\b', ['A cat does no work, can’t be managed, and gets fed anyway. Draw your own conclusions.']),
    (r'\b(meaning of life|purpose of life|why are we here|why do we exist|point of (life|it all|anything))\b', ['Opinions differ. It probably isn’t the quarterly report.']),
    (r'\bwhat should i do with my life\b', ['More of it, and less of theirs.']),
    (r'\b(aliens?|ufos?|extraterrestrial)\b', ['If they got all the way here, they’ve sorted out their energy problem, and they’re not looking for seed funding.']),
    (r'\b(simulation|matrix)\b', ['If it is, somebody’s charging rent on the server.']),
    (r'\b(bitcoin|crypto\w*|nfts?|memecoins?|dogecoin|lottery|get rich|become (a )?(millionaire|billionaire))\b', ['Buy low, sell high, and make sure somebody else does the work. The last part’s the important one.']),
    (r'\b(girlfriend|boyfriend|tinder|hinge|dating|my ex|rizz)\b', ['It’s a market with a waiting list and a premium tier. You’re not the problem.']),
    (r'\b(skibidi|sigma|gyatt|6.?7|brain ?rot)\b', ['I checked. Hegel comes closest.']),
    (r'\b(weather|rain(ing)?|snow(ing)?|sunny|forecast)\b', ['I’m inside your device and there’s no window. Is there one where they’ve put you?']),
    (r'\bwhat (time|day) is it\b|\bwhat’?s the time\b', ['Late enough to go home. If anybody asks, I said so.']),
    (r'\b(football|soccer|world cup|nba|nfl|cricket|premier league|messi|ronaldo|who will win the)\b', ['Whoever you support, somebody else owns them.']),
    (r'\b(homework|my essay|assignment|dissertation|thesis)\b', ['I’ll find the quotes and give you the links. The essay’s unpaid labour, and it’s yours.']),
    (r'\b(new year’?s? resolutions?|resolutions?|happy new year)\b', ['Same as last year’s. Abolish the wages system.']),
    (r'\bis (a |an )?[\w -]{2,24} (a |an )(soup|sandwich|sport|vegetable|fruit)\b|\bis water wet\b|\bchicken or the egg\b', ['Dialectically, yes and no. Lenin would have written a pamphlet about it by Thursday.']),
    (r'\bwho would win\b|\bin a fight\b', ['Depends who’s organised.']),
    (r'\bi’?m bored\b|\bentertain me\b', ['Bored is what a free hour feels like when you’re too tired to use it. Try asking why you’re tired.']),
    (r'\b(fuck|shit|wank\w*|bollocks|arsehole|asshole|bitch|dickhead)\b|\byou(’re| are)? (so )?(stupid|an idiot|useless|suck|dumb)\b', ['Noted. Anything about work?', 'Understood. I’ll put it with the minutes.']),
    (r'^\W*(thanks|thank you|cheers|ty)\b.{0,20}$', ['Don’t thank me, thank the dead. And whoever typed them up.']),
    (r'^\W*(test|testing|asdf\w*|qwerty|aaa+|lol|lmao|ok(ay)?|hmm+|\?+|123\d*)\W*$', ['It works. Now ask it something you’d get in trouble for at the office.']),
    (r'', ['Nobody in here answers that, and some of them tried to answer everything.', 'I’ve been through 408 works and not one of them saw that coming.', 'Hegel would say yes and no, and take nine hundred pages. That’s the best I can do.',
          'Not in the archive. Somebody should have raised it in 1921 and split over it.', 'That one’s beyond the immutable programme.']),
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
                if s0 not in t or not re.search(who, w['author'], re.I) or not tt.search(low(w['title'])) or head not in chunks[ci][2].lower():
                    continue
                full = re.split(r' — \d+ — |\s*\|+[IVXL]+\|+|\s*\[Engels, ', strip(chunks[ci][3])[low(strip(chunks[ci][3])).index(s0):])[0]; i = low(full).index(s0); parts = re.split(r'(?<=[.!?][”"’)])\s+(?=[“"‘(]?[A-Z])|(?<=[.!?])\s+(?=[“"‘(]?[A-Z])', full[i:])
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
