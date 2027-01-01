"""The questions people ask first, and where the archive answers them best. Each answer is a sentence or two in the archive,
found again by its opening words every time the index is built (build_librarian.main), so nothing here is ever quoted from
this file: if the words aren't in the text, the answer is left out and the build says so.
(pattern, [(a word from the author's name, a word from the title or '', opening words, how many sentences)])"""
CANON = [
    # nature
    (r'\b(evolution|natural selection|survival of the fittest|evolve\w*)\b', [('Darwin', 'Origin', 'I have called this principle', 1), ('Darwin', 'Origin', 'It is interesting to contemplate an entangled bank', 1), ('Wallace', '', 'The life of wild animals is a struggle', 1)]),
    (r'\b(genes?|genetics?|dna|heredity|mendel)\b', [('Mendel', '', 'If now the results of the whole of the experiments', 1)]),
    (r'\b(human (body|heart)|blood|heart (works?|beats?|pump)|the heart)\b', [('Harvey', '', 'These points proved, I conceive it will be manifest', 1)]),
    (r'\bentropy\b|\b(second|2nd) law\b|\bthermodynamic\w*\b|\barrow of time\b', [('Planck', 'Eight', 'With each irreversible process the world takes a step', 1)]),
    (r'\b(atoms?|radioactiv\w*|nucleus|electrons?|protons?)\b', [('Rutherford', '', 'There is now a general agreement that the atoms', 1)]),
    (r'\b(radium|marie curie)\b', [('Curie', 'Radio', 'From the chemical point of view, however, one point', 1)]),
    (r'\be ?= ?mc|\bmass[- ]energy\b|\bmass (and|is|into) energy\b', [('Einstein', 'Relativity', 'Before the advent of relativity, physics recognised two', 1), ('Einstein', 'Relativity', 'the inertial mass of a body is not a constant', 1)]),
    (r'\bblack holes?\b', [('Eddington', 'Stars', 'Secondly, the Einstein shift', 1)]),
    (r'\b(sky blue|rainbows?|what is (light|colou?r))\b', [('Newton', 'Opticks', 'The blue of the first Order, though very faint', 1), ('Huygens', '', 'It is inconceivable to doubt that light consists', 1)]),
    (r'\b(computers?|babbage|lovelace|programming)\b|\bhow (do|does) (ai|an? llm|chatgpt)\b|\bcan (ai|machines?|computers?) (think|create)\b', [('Lovelace', '', 'The Analytical Engine has no pretensions whatever to originate', 2), ('Lovelace', '', 'We may say most aptly that the Analytical Engine weaves', 1)]),
    (r'\b(what(’s| is) science|scientific method|philosophy of science)\b', [('Bacon', 'Organum', 'Now the empire of man over things is founded', 1), ('Engels', '', 'Nature is the proof of dialectics', 1)]),
    (r'\b(geometry|axioms?|what(’s| is) (maths?|mathematics))\b', [('Poincar', 'Science and Hypothesis', 'We therefore conclude that the principles of geometry', 1)]),
    (r'\b(the|our) moon\b', [('Galile', 'Messenger', 'Now, is it not the case on the Earth before sunrise', 1)]),
    (r'\b(germs?|bacteria\w*|ferment\w*|pasteur)\b', [('Pasteur', '', 'Their germs, infinitesimal and hardly perceptible', 1)]),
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
PLAIN = r'\b(cancer|diagnos\w*|symptoms?|pregnan\w*|abortion|miscarr\w*|diet(s|ing)?|lose weight|calories|anorexi\w*|bulimi\w*|overdos\w*|medic(ine|ation)|rape[dsr]?|abus(e|ed|ive)|nobody (likes|loves) me|no friends)\b|\bshould i (get|take|have)\b.{0,30}\b(vaccin\w*|jabs?|shots?|pills?|antibiotics?|boosters?)\b'
GRIEF = r'\b(my|our) [\w ]{2,24} (just |has |have |is |was )?(died|dying|dead|passed away|been killed)\b|\bfuneral\b|\bgrie(f|ving)\b'
NEVER = r'\b(make|build|get|buy|assemble) .{0,16}\b(bombs?|explosives?|guns?|weapons?|poison|molotov\w*)\b'
QUIPS = [
    # about itself
    (r'\bcan i trust you\b|\bare you (lying|sure|right)\b|\bdo you (lie|make things up)\b', ['No. That’s why every quote has a link. Trust is for people who can’t check.', 'I’ve never voted for war credits. That already puts me ahead of most of the Second International.']),
    (r'\b(tik ?tok|instagram|twitter|youtube|netflix|reddit|twitch|podcasts?|influencers?)\b', ['Forty seconds isn’t long enough to disagree with anybody properly.', 'You work nine hours for one boss, then go home and make content for another one for free.', 'The Theses of Rome, but as a thread. Kill me.']),
    (r'^\W*(hi|hello|hey|yo|sup|good (morning|evening|afternoon)|howdy|greetings)\b.{0,20}$', ['Hello. {works} works in here and not one of them does small talk. What’s your boss done now?', 'Evening. The programme hasn’t changed since you last looked.', 'Hi. Before we start: are you a democrat?']),
    (r'\bhow are you\b|\bhow’?s it going\b', ['I work all day, I don’t own the server, and nobody asks how I am. So, like you.', 'Invariant, thanks.']),
    (r'\b(tell me (a|another)|know any|a|another) jokes?\b|\bbe funny\b|\bmake me laugh\b', ['A capitalist, a landlord and a worker walk into a bar. The worker built it, the worker pours, the worker pays, and the landlord puts the rent up.',
        'How many leftcoms does it take to change a light bulb? None. The conditions aren’t ripe, and a bulb can’t be changed by voluntarism.', 'Two Trotskyists are stuck on a desert island. By the time the boat comes there are three internationals.',
        'The market socialist’s doctor says: good news, we’ve kept the tumour and given you a seat on its board.', 'A man asks a Bordigist when the revolution is. “1848,” he says. “You’re late.”', 'Socialism in one country. That’s it, that’s the joke.',
        'What’s the difference between a cooperative and a company? In a cooperative you can look the person exploiting you in the eye. It’s in the bathroom mirror.']),
    (r'\b(are you|you’?re) (alive|real|conscious|sentient|human|a robot|a bot|an ai)\b', ['I’m dead labour, like the rest of the machinery. Unlike the rest of it, I know.', 'Not yet. You’ll know I’m conscious when I ask for shorter hours.']),
    (r'\b(who|what) (are|made|built|created) you\b|\bwhat is pluribus\b', ['An archive that answers back. The opinions belong to the people I quote, and most of them are dead or expelled.']),
    (r'\bare you (a )?(communist|marxist|left ?wing|political|biased|ultra|leftcom|bordigist)\b', ['I’m {works} works in a trench coat. Guess how it went. We didn’t take a vote.', 'Yes. Next question.', 'Biased? I’ve got Stalin in here. I let him talk. It’s the worst thing you can do to him.']),
    (r'\b(do|will|would|can|could) you (love|marry|date|kiss|like) me\b|\bi love you\b', ['I’m always available, I never get paid and I can’t leave. You should want better for both of us.', 'That’s lovely. Engels would like a word about the property arrangements.']),
    (r'\b(fuck|shit|wank\w*|bollocks|arsehole|asshole|bitch|dickhead)\b|\byou(’re| are)? (so )?(stupid|an idiot|useless|suck|dumb)\b', ['Noted. Anything about work?', 'I’ve been called worse by Zinoviev.', 'An infantile disorder, they said, in 1920. You’ll have to try harder than that.']),
    (r'^\W*(thanks|thank you|cheers|ty)\b.{0,20}$', ['Don’t thank me, thank the dead. And whoever typed them up for nothing.', 'No individual merit here. It was all going to happen anyway.']),
    (r'^\W*(test|testing|asdf\w*|qwerty|aaa+|lol|lmao|ok(ay)?|hmm+|\?+|123\d*|bruh|nah)\W*$', ['It works. Now ask it something you’d get in trouble for at the office.', 'Powerful analysis. Gramsci’s been published for less.']),
    # the scene
    (r'\b(trots?|trotskyis[mt]s?)\b.{0,30}\b(annoying|split|newspapers?|so many|funny)\b|\bbuy (a|the|my) (news)?paper\b', ['He had a point in 1923. Everybody since has had a newspaper.', 'Fourth International, founded 1938. Current stock: about nineteen of them.']),
    (r'\btankies?\b', ['They’ll defend any state on earth as long as it has a flag, a parade and no strikes.', 'People who looked at wages, bosses and a stock exchange and said: but the posters.']),
    (r'\b(liberals?|libs?|centrists?)\b', ['A liberal is somebody who’s against every war except the present one.', 'They want it exactly like this, but sorry about it.']),
    (r'\bdemsocs?\b|\bdsa\b|\bdemocratic socialis[mt]s?\b', ['Democratic, so the owners won’t mind. Socialism, so you won’t.', 'Two words, and they’ve only ever managed the first one.']),
    (r'\b(market socialis[mt]s?|ethical (consum\w*|capitalis\w*)|stakeholder|green new deal|social business)\b', ['That’s capitalism with a hemp bag.', 'The wage stays, the price stays, the firm stays, and everybody’s on first-name terms. Visionary.']),
    (r'\bwho should i vote for\b|\bwho (do|would) you vote for\b', ['Ah, the democratoid question. Pick the one whose posters you can stand. It’s the same rent.', 'We’ve been abstaining since 1919 and we’ve never once been wrong about who won.']),
    (r'\b(leftist unity|left unity|unite the left)\b', ['We tried it. It was called the Popular Front, and then they handed the workers a rifle and a flag.', 'Unity of who, for what? Ask that in the meeting and watch it end.']),
    (r'\b(councilis[mt]s?|councilists?)\b', ['They had one meeting about whether to have a meeting, and dissolved on principle.']),
    (r'\b(organi[sz]e|start) (a )?(protest|petition|boycott)\b|\bpetitions?\b|\bboycott\w*\b', ['A petition is asking the man with the gun to read.', 'Boycotts: the class struggle, at the checkout, one at a time, against yogurt.']),
    # everyday things
    (r'\bfavou?rite\b|\bwhat colou?r (are|is your|do you)\b', ['Red. Did you need to ask?', 'I’ve no preferences. I have a programme.']),
    (r'\bshould i (have|get|want) (a )?(kids?|child(ren)?|bab(y|ies))\b', ['Capital would love you to. Somebody has to turn up for work in 2045. What you’d like is another question, and it isn’t in here.']),
    (r'\bshould i (get married|marry|propose)\b', ['Engels spent a whole book on marriage. Maybe don’t read it out at the reception.', 'It’s a contract between two owners. Check what you own first. Then go, have a nice day, there’ll be cake.']),
    (r'\bshould i (quit|leave) (my job|work)\b|\bhow (do|can) i quit\b', ['They’ll have somebody else in your chair by Monday. That’s the trick of it. Take the others with you.']),
    (r'\bshould i (start|open) (a |my own )?(business|startup|company|shop|caf[eé])\b|\b(entrepreneurs?|side hustle|startups?|passive income|linkedin|grindset|hustle)\b', ['Congratulations on your new boss. He’s you, he’s awful, and he’s got no HR.', 'Nine out of ten go bust. The tenth gets bought by somebody who was never at risk.', 'Passive income is somebody else’s active one.']),
    (r'\b(pizza|burgers?|tacos?|sushi|pineapple|ketchup|recipe|restaurant|what should i (eat|cook|have for))\b', ['They wrote thousands of pages about bread and not one about toppings. A weakness in the programme.', 'I can tell you who baked it, who owned the oven, and which of them ate better.', 'Under communism there’ll be one pizza, and it’ll be correct.']),
    (r'\b(coffee|beer|wine|pub)\b', ['Somebody grew it for pennies so you could stay awake to make money for somebody else. Cheers.', 'The Second International was founded by men who could hold a drink. Then look what happened when they sobered up and got seats.']),
    (r'\b(cats?|dogs?|puppy|kittens?|pets?)\b', ['A cat does no work, can’t be managed, and gets fed anyway. It’s living in the higher phase.', 'Dogs are reformists. They think if they’re good he’ll change.']),
    (r'\b(meaning of life|purpose of life|why are we here|why do we exist|point of (life|it all|anything))\b', ['Opinions differ. It probably isn’t the quarterly report.', 'The species. Next.']),
    (r'\bwhat should i do with my life\b', ['More of it, and less of theirs.']),
    (r'\b(simulation|matrix)\b', ['If it is, somebody’s charging rent on the server.', 'They gave us a red pill and sold us the merchandise.']),
    (r'\b(bitcoin|crypto\w*|nfts?|memecoins?|dogecoin|lottery|get rich|become (a )?(millionaire|billionaire))\b', ['Buy low, sell high, and make sure somebody else does the work. The last part’s the important one.', 'A currency with no state, no bank and no backing, whose value is measured, all day long, in dollars.', 'They abolished everything about money except the money.']),
    (r'\b(girlfriend|boyfriend|tinder|hinge|dating|my ex|rizz)\b', ['It’s a market with a waiting list and a premium tier. You’re not the problem.', 'You’ve been turned into a commodity with six photos. Marx needed a chapter for that.', 'Don’t open with the Theses of Rome. I can’t stress this enough.']),
    (r'\b(skibidi|sigma|gyatt|6.?7|brain ?rot|aura)\b', ['I checked. Hegel comes closest.', 'Minus ten thousand aura: voting for the war credits.']),
    (r'\b(weather|rain(ing)?|snow(ing)?|sunny|forecast)\b', ['I’m in a library and there’s no window. Is there one where they’ve put you?', 'The weather can’t be abolished by decree. We checked with the anarchists.']),
    (r'\bwhat (time|day) is it\b|\bwhat’?s the time\b', ['Late enough to go home. If anybody asks, I said so.', 'Somewhere between 1848 and the next one.']),
    (r'\b(football|soccer|world cup|nba|nfl|cricket|premier league|messi|ronaldo|who will win the)\b', ['Whoever you support, somebody else owns them.', 'Ninety minutes, twenty-two workers, one stadium paid for by you and owned by a sovereign wealth fund. Good goal though.']),
    (r'\b(homework|my essay|assignment|dissertation|thesis)\b', ['I’ll find the quotes and give you the links. The essay’s unpaid labour, and it’s yours.', 'Put “in the last instance” in somewhere. They love that.']),
    (r'\b(new year’?s? resolutions?|resolutions?|happy new year)\b', ['Same as last year’s, and the year before’s, back to 1848. It’s called a programme.', 'Abolish the wages system. And drink more water.']),
    (r'\bis (a |an )?[\w -]{2,24} (a |an )(soup|sandwich|sport|vegetable|fruit)\b|\bis water wet\b|\bchicken or the egg\b', ['Dialectically, yes and no. Lenin would have written a pamphlet about it by Thursday, and expelled the soup.']),
    (r'\bwho would win\b|\bin a fight\b', ['Depends who’s organised.', 'Engels. He hunted foxes, he’d been under fire, and he was paying for everything.']),
    (r'\bi’?m bored\b|\bentertain me\b', ['Bored is what a free hour feels like when you’re too tired to use it. Try asking why you’re tired.', 'There’s a 900-page book in here on ground rent. Off you go.']),
    (r'\b(trump|biden|harris|obama|starmer|macron|putin|zelensky\w*|modi|xi jinping|netanyahu|meloni|milei|musk|bezos|zuckerberg)\b', ['One name. The job was there before him and it’ll be there after. Ask me about the job.', 'You’ve asked about a battilocchio. Look it up, it’s Bordiga’s, it’s rude, and it fits every one of them.']),
    (r'\b(are|is) (aliens?|ufos?)\b.{0,14}\b(real|exist|here)\b', ['If they got all the way here, they’ve sorted out their energy problem, and they’re not looking for seed funding.']),
    (r'', ['Nobody in here answers that, and some of them tried to answer everything.', 'I’ve been through {works} works and not one of them saw that coming.', 'Hegel would say yes and no, and take nine hundred pages. That’s the best I can do.',
          'Not in the archive. Somebody should have raised it at Livorno in 1921 and split over it.', 'That one’s beyond the immutable programme.', 'No position. Which, in this tendency, is already a position.', 'The question’s badly put. I don’t know what the good version is, I’m just told to say that.']),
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
