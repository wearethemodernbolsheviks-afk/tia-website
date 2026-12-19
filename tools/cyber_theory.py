"""/plan/theory/: cybernetics as one field of study for a planned economy. Imported by build_cyber.py."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

GOTHA = '/archive/marx/critique-of-the-gotha-programme/'
MECW25 = '/archive/marx/collected-works-25/'

BODY = f"""
<p class="dk-lede">Cybernetics was born split into pieces. Control engineers took the feedback loops, statisticians took the forecasting, operations researchers took the optimisation, systems theorists took the diagrams, and economists took the argument about whether any of it could run a society. Each piece is solid. Together they answer a question none of them answers alone: how can millions of people govern the work they do together, on purpose, without a market and without a tyrant? This page puts the pieces back into one field and states its laws. <a href="/plan/">The cybernetic plan</a> is built from them, law by law.</p>

<h2>What the field is about</h2>
<p>Norbert Wiener gave the science its name in 1948, in a book subtitled <i>Control and Communication in the Animal and the Machine</i>. The word comes from the Greek for a steersman. A steersman does not calculate the whole voyage in advance and then shut his eyes. He watches the drift, corrects, watches again. That is the core idea: a system keeps to its goal by measuring the difference between where it is and where it should be, and feeding that difference back into what it does next.</p>
<p>The object of this field is narrower and harder: <b>the social labour of a whole society, treated as a system to be regulated</b>. Its parts are workplaces, households and the flows of goods and work between them. It is disturbed constantly, by weather, breakdowns, epidemics and changes of taste, and by new ideas. The thing to be kept steady, what Ross Ashby called the essential variables, is not profit. It is whether people get what they need and want, how many hours they have to work for it, and whether the planet can carry it.</p>
<p>Marx and Engels already saw the measure. In a society that holds the means of production in common, Engels wrote,</p>
<blockquote>Society can simply calculate how many hours of labour are contained in a steam-engine, a bushel of wheat of the last harvest, or a hundred square yards of cloth of a certain quality.<cite><a href="{MECW25}#p1245">Engels, Anti-Dühring, 1878</a></cite></blockquote>
<p>What they did not have was a way to do that calculation for millions of products, keep it current, and act on it fast enough to matter. That is the gap cybernetics fills.</p>

<h2>Where it comes from</h2>
<ul class="cy-src" style="font-size: 16px">
<li><b>1875.</b> Marx, in the <a href="{GOTHA}">Critique of the Gotha Programme</a>, describes certificates for hours worked, paid after deductions for common funds, which cannot circulate as money.</li>
<li><b>1912–1917.</b> Alexander Bogdanov publishes <i>Tektology</i>, a universal science of organisation. It anticipates much of what Wiener and von Bertalanffy later made famous, and was largely forgotten for half a century.</li>
<li><b>1920.</b> Ludwig von Mises argues that without market prices for means of production, rational economic calculation under socialism is impossible. The socialist calculation debate begins.</li>
<li><b>1939.</b> Leonid Kantorovich, in Leningrad, publishes <i>Mathematical Methods of Organizing and Planning Production</i>, the birth of linear programming. He finds that every optimal plan carries a set of numbers valuing its scarce resources. To get past the censors he calls them "objectively determined valuations"; the West later calls them shadow prices.</li>
<li><b>1945.</b> Friedrich Hayek's "The Use of Knowledge in Society": the knowledge a plan needs is scattered, local and often unspoken, and prices gather it as no centre could.</li>
<li><b>1948.</b> Wiener's <i>Cybernetics</i>; Claude Shannon's mathematical theory of communication. Information becomes something that can be measured.</li>
<li><b>1952 and 1956.</b> Ross Ashby's <i>Design for a Brain</i> and <i>An Introduction to Cybernetics</i>, the first textbook of the field, with the law of requisite variety.</li>
<li><b>1959.</b> Anatoly Kitov writes to Khrushchev proposing a national network of computer centres to manage the Soviet economy. It is rejected, in part because the military will not share its computers with civilian planners.</li>
<li><b>1960.</b> Rudolf Kálmán publishes the filter that bears his name: the best estimate of a hidden state from noisy measurements, updated one observation at a time.</li>
<li><b>1962–1970.</b> Viktor Glushkov proposes OGAS: a computer centre in Moscow, up to 200 regional centres and up to 20,000 local terminals, planning the economy in real time. Ministries resist; in 1970 the funding is refused.</li>
<li><b>1967.</b> Oskar Lange, near the end of his life, answers Hayek: "Let us put the simultaneous equations on an electronic computer and we shall obtain the solution in less than a second."</li>
<li><b>1970.</b> Roger Conant and Ross Ashby prove "Every good regulator of a system must be a model of that system".</li>
<li><b>1971.</b> P. J. Harrison and C. F. Stevens publish a Bayesian method of short-term forecasting that spots sudden changes in a series.</li>
<li><b>1971–1973.</b> In Chile, under Allende, Stafford Beer's team builds Project Cybersyn: a telex network to factories, Cyberstride (forecasting software built on Harrison and Stevens), an economic simulator and an operations room. It is built on Beer's viable system model, which he sets out in <i>Brain of the Firm</i> (1972). The coup of September 1973 ends it.</li>
<li><b>1970s.</b> Heinz von Foerster's second-order cybernetics, the cybernetics of observing systems; Humberto Maturana and Francisco Varela's autopoiesis, systems that produce themselves.</li>
<li><b>1993.</b> Paul Cockshott and Allin Cottrell, <i>Towards a New Socialism</i>: labour-time accounting, a plan-balancing algorithm with a "harmony" objective, and consumer goods marketed so that their prices feed back into the plan. They show that labour values for a whole economy can be computed by iteration in minutes, not centuries.</li>
<li><b>2013 to now.</b> Lucas Engelhardt puts a number on the old objection: even the world's fastest computers would need years. Allin Cottrell (2021) replies that the algorithm was the wrong one, and a suitable iterative method on a petaflop machine needs minutes; Cwik and Engelhardt reply in turn. Jan Philipp Dapprich simulates optimal planning with consumer feedback and argues for non-circulating tokens; with Dan Greenwood he argues that the hard part is knowledge, not computation.</li>
</ul>

<h2>The laws</h2>
<p>These are the laws of the field as one body. Each says where it comes from, what it demands of a planned economy, and which part of <a href="/plan/">the engine</a> obeys it.</p>
<ol class="cy-ax">
<li><b>The closed loop.</b> A system is governed by comparing what happened with what was meant to happen and feeding the difference back. An open plan, drawn once and executed blind, fails at the first disturbance. <i>Wiener, 1948.</i> In the engine: the plan is redrawn every four weeks from what people actually took. <code>ops.js · week(), replan()</code></li>
<li><b>One measure.</b> Social labour time is the common measure of what things cost society. It is objective, additive and the same for everyone: an hour is an hour. The labour value of a product is its direct labour plus the labour in all its inputs, all the way back: v = l + vA. <i>Marx; Engels, 1878.</i> In the engine: every product's labour value, from the real US table. <code>core.js · labourValues()</code></li>
<li><b>Requisite variety.</b> A regulator can only hold down as much variety as it has itself. In Ashby's words, "only variety can destroy variety". No centre can see or decide everything. Variety must be <i>attenuated</i> on the way up (summaries, exceptions, alarms) and <i>amplified</i> on the way down (local autonomy to act). <i>Ashby, 1956.</i> In the engine: the operations room sees four alarm states per unit, not every number; units fix their own trouble first. <code>ops.js · alarms</code></li>
<li><b>A model inside.</b> Every good regulator of a system must be a model of that system. A planner who only reacts to price signals is always late; one who models demand can act before the shelves empty. <i>Conant and Ashby, 1970.</i> In the engine: choose "a model of demand" or "feedback on prices alone" and watch the difference. <code>ops.js · P.model</code></li>
<li><b>Signal and noise.</b> Measurements are noisy. A regulator must estimate the true state, know how surprised to be by each new figure, and tell a change of level from a bad week. <i>Kálmán, 1960; Harrison and Stevens, 1971.</i> In the engine: a Kalman filter on every unit's performance and every good's demand, with a two-sided change detector, as Cyberstride did for Cybersyn. <code>core.js · kfStep()</code></li>
<li><b>Recursion.</b> Viable systems contain viable systems. A workshop, a factory, an industry, a region and the world each have the same structure, and each can govern itself, talking to the level above only about what it cannot settle alone. <i>Beer, 1972.</i> In the engine: the world economy is solved by 44 regional planners that share only what crosses their borders, and gets the same answer as one central solve. <code>world.js</code></li>
<li><b>Five functions.</b> Every viable system needs five: System 1 does the work; System 2 stops the parts from oscillating against each other; System 3 allocates resources and runs the here and now; System 3* audits; System 4 looks outward and ahead; System 5 sets policy and identity. Remove one and the system fails in a predictable way. <i>Beer, 1972, 1979.</i> In the engine: each is a working part of the operations room. <code>ops.js</code></li>
<li><b>Delay breeds oscillation.</b> A feedback loop with a long delay and a strong response swings: too little, then too much, then too little. The farmer who plants what sold dear last year is the classic case. Damping is not timidity; it is stability. <i>Control theory; Beer's System 2.</i> In the engine: switch System 2 off and watch the targets swing. <code>ops.js · P.s2</code></li>
<li><b>Escalation with a clock.</b> What cannot be absorbed below must reach the top, and quickly. Beer's algedonic signals (from the Greek for pain and pleasure) bypass the normal channels when a lower level has failed to cope within a set time. <i>Beer, 1972.</i> In the engine: an alarm stays with the unit, then goes to the planners after four weeks, then to policy after nine. <code>ops.js · U.age</code></li>
<li><b>Duality.</b> Every optimal plan carries valuations of whatever limits it. The value of one more hour of labour, or one more unit of a bottleneck's capacity, falls out of the same calculation as the plan itself. These are not market prices; they are facts about the plan. <i>Kantorovich, 1939.</i> In the engine: λ, the shadow price of an hour, and μ, the shadow price of each unit's capacity. New investment goes where μ is highest. <code>core.js · plan()</code></li>
<li><b>Harmony.</b> A shortfall below target hurts more than a surplus above it pleases. So the plan's objective must be concave, punishing shortages steeply, and it can weight necessities above luxuries. <i>Cockshott, 1990; Cockshott and Cottrell, 1993.</i> In the engine: H(s) = s/2 above target, −s² below; every good is cut by λ/(2p) when labour is short, less for high priority p. <code>core.js · harmony()</code></li>
<li><b>Computational economy.</b> A method of planning is only as good as its cost. The input-output structure of a real economy is sparse: each product is made from a handful of others. Methods that work over the actual links, by iteration, cost in proportion to the links; methods that invert the whole matrix cost in proportion to its cube and are hopeless. <i>Cockshott and Cottrell, 1993; Cottrell, 2021.</i> In the engine: nothing is ever inverted. The scale test runs a million products on your device. <code>core.js · fixpoint()</code></li>
<li><b>Non-circulation.</b> Tokens that distribute the social product must be cancelled when they are used. They cannot be lent, cannot earn, cannot buy means of production and so cannot become capital. They are, as Marx said of Owen's labour money, no more money than a theatre ticket. <i>Marx, 1875; Cockshott and Cottrell, 1993; Dapprich, 2022.</i> In the engine: vouchers are credited per hour after the deductions and cancelled on purchase. <code>ops.js · agents</code></li>
<li><b>The observer is inside.</b> Planners are part of the system they plan. Reports are actions, and people who report have reasons. Units that produce themselves, in Maturana and Varela's sense, have their own interests and their own knowledge. A cybernetics that forgets this becomes surveillance. <i>Von Foerster; Maturana and Varela.</i> In the engine: units can lie, and System 3* audits catch them; and System 5, the policy, is in your hands, standing for the democratic bodies a real plan would answer to. <code>ops.js · bias, audit</code></li>
</ol>

<h2>How the laws fit together</h2>
<p>Put the laws side by side and they turn out to be one loop, seen from different sides.</p>
<table class="cy-map">
<tr><th>Function</th><th>What it does</th><th>Laws</th><th>Method</th></tr>
<tr><td>System 5: policy</td><td>Decides the working week, the size of the common funds, priorities, ecological limits</td><td>XIV, XI</td><td>Democratic decision; harmony weights</td></tr>
<tr><td>System 4: intelligence</td><td>Forecasts demand, invests in new capacity</td><td>IV, V, X</td><td>Kalman filters; investment by shadow price</td></tr>
<tr><td>System 3: control</td><td>Draws the plan for the coming period</td><td>II, X, XI, XII</td><td>Harmony maximised under labour and capacity limits, by dual ascent over the sparse table</td></tr>
<tr><td>System 3*: audit</td><td>Checks that reports are true</td><td>XIV</td><td>Random spot checks</td></tr>
<tr><td>System 2: coordination</td><td>Damps swings between plans</td><td>VIII</td><td>Limits on the change of each target per cycle</td></tr>
<tr><td>System 1: operations</td><td>Produces; fixes its own trouble</td><td>III, VI</td><td>Local autonomy; capacity, efficiency and inputs bind</td></tr>
<tr><td>Algedonic channel</td><td>Carries what the lower levels cannot absorb straight to policy</td><td>IX, III</td><td>Alarms with time limits</td></tr>
<tr><td>Distribution</td><td>Gets the product to people and reads what they want</td><td>I, XIII</td><td>Labour vouchers; voucher prices that clear stocks, read back by the plan</td></tr>
</table>
<p>In words: people work and are credited in hours, minus what society keeps back for its common funds. They spend their vouchers on goods priced at labour value. Where a good runs short, its voucher price rises above its value; where it piles up, it falls. The planners read those ratios, and their forecasts of what people would take at value, and set new targets. They find the plan that comes closest to the targets, in the harmony sense, within the hours people are willing to work and the capacity that exists, and they learn as they do it which hours and which machines are scarcest. Units carry out the plan and handle what they can; what they cannot handle rises, on a clock, until someone with the power to act sees it. Investment goes where the bottlenecks are. Then the loop turns again.</p>
<p>Nothing in this loop is a market. Nobody buys labour, nobody owns the means of production, nothing earns interest. But nothing in it is blind command either. It is a steersman's loop, at the scale of a society.</p>

<h2>The objections, and where they stand</h2>
<h3>Mises: no prices, no calculation</h3>
<p>Mises argued in 1920 that without markets in means of production there would be no prices to compare one way of producing with another, so a socialist economy would be groping in the dark. Two answers have accumulated. The labour value of every product can be computed exactly from the input-output structure, and Kantorovich showed that an optimal plan produces its own valuations of every scarce resource as a by-product. Calculation does not need a market. It needs data and arithmetic.</p>
<h3>Hayek: the knowledge is scattered</h3>
<p>Hayek's objection runs deeper. The knowledge that matters is local, changing and often unspoken: the man on the spot knows things no form can capture, and prices gather that knowledge without anyone having to know it all. This is a serious point, and it is a cybernetic point: it is the law of requisite variety. The answer the field gives is not a bigger centre. It is a structure in which most variety is absorbed where it arises, by units with real autonomy, while feedback from what people actually take tells the plan what it could not have known in advance. Whether that is enough, especially for invention and new products, is the most important open question.</p>
<h3>Computation: the numbers are too big</h3>
<p>Engelhardt (2013) estimated that solving a whole economy would take the world's fastest computers years. Cottrell (2021) showed that the estimate rests on Gaussian elimination, the wrong method for a sparse problem, and that a suitable iterative method on a petaflop machine needs minutes; Cwik and Engelhardt replied, correcting errors on both sides and adding production to the problem. The engine's own scale test lets anyone check the order of magnitude on their own device.</p>
<h3>The epistemological critique</h3>
<p>Dapprich and Greenwood argue that recent "cybersocialist" proposals answer the computational side and leave the epistemological side open: how the information gets known in the first place, how incentives shape what is reported, how innovation happens. That is fair, and it is where the field's research has to go.</p>

<h2>What is still open</h2>
<ul>
<li><b>Physical units and choice of method.</b> A real plan counts tonnes and kilowatt-hours across millions of products, and chooses between ways of making each. That turns the plan into a very large linear programme. Iterative and decomposed methods exist; they have to be proved at scale.</li>
<li><b>Innovation.</b> New products and techniques are a change in the table itself. The field needs a theory of how a planned economy searches, tests and adopts, and of System 4 as a place where that happens.</li>
<li><b>Ecology.</b> Labour time alone undercounts nature. Multi-criteria plans, or valuations of resources as Dapprich computes them, must keep the economy within what the planet can carry.</li>
<li><b>Honest data.</b> Reports are actions (law XIV). Audit, transparency and the absence of reasons to lie matter more than any algorithm.</li>
<li><b>Democracy as System 5.</b> Beer experimented with "syntegrity" for groups to reach decisions as equals, and with meters through which people could signal satisfaction directly. How millions decide the policy settings, and how fast, is a design problem as real as the arithmetic.</li>
<li><b>Trade and transition.</b> A planned economy will border unplanned ones for a long time.</li>
</ul>

<h2>Read further</h2>
<h3>In the archive</h3>
<ul class="cy-src">
<li>Marx, <a href="{GOTHA}#p58">Critique of the Gotha Programme</a> (1875): the deductions for common funds, and the <a href="{GOTHA}#p71">certificates for hours worked</a>.</li>
<li>Engels, <a href="{MECW25}#p1245">Anti-Dühring</a> (1878): society calculating the hours in a steam-engine.</li>
<li><a href="/archive/marx/">Marx</a> and <a href="/archive/engels/">Engels</a>, in full; <a href="/archive/lenin/">Lenin</a> on accounting and control.</li>
</ul>
<h3>Elsewhere</h3>
<ul class="cy-src">
<li>Norbert Wiener, <i>Cybernetics: Or Control and Communication in the Animal and the Machine</i>, 1948.</li>
<li>W. Ross Ashby, <i>An Introduction to Cybernetics</i>, 1956, <a href="https://archive.org/details/introductiontocy00ashb">free at the Internet Archive</a>.</li>
<li>Roger C. Conant and W. Ross Ashby, "Every good regulator of a system must be a model of that system", <i>International Journal of Systems Science</i>, 1970.</li>
<li>Stafford Beer, <i>Brain of the Firm</i>, 1972; <i>The Heart of Enterprise</i>, 1979.</li>
<li>Eden Medina, <i>Cybernetic Revolutionaries: Technology and Politics in Allende's Chile</i>, 2011.</li>
<li>Benjamin Peters, <i>How Not to Network a Nation: The Uneasy History of the Soviet Internet</i>, 2016; and his essay <a href="https://aeon.co/essays/how-the-soviets-invented-the-internet-and-why-it-didn-t-work">on Kitov and Glushkov at Aeon</a>.</li>
<li>L. V. Kantorovich, "Mathematical Methods of Organizing and Planning Production", 1939; English translation in <i>Management Science</i>, 1960.</li>
<li>Oskar Lange, "The Computer and the Market", 1967, <a href="https://calculemus.org/lect/L-I-MNS/12/ekon-i-modele/lange-comp-market.htm">online</a>.</li>
<li>W. Paul Cockshott and Allin Cottrell, <i>Towards a New Socialism</i>, 1993, <a href="https://www.dcs.gla.ac.uk/~wpc/reports/tns.epub">free from the author</a>; Cockshott, <a href="https://www.dcs.gla.ac.uk/~wpc/reports/plan_with_AIT.html">"Application of Artificial Intelligence Techniques to Economic Planning"</a>; Cottrell and Cockshott, <a href="https://users.wfu.edu/cottrell/socialism_book/calculation_debate.pdf">"Calculation, Complexity and Planning"</a>, 1993.</li>
<li>Allin Cottrell, <a href="https://users.wfu.edu/cottrell/socialism_book/engelhardt_critique.pdf">"Critique of Engelhardt on planning"</a>, 2021; Paul Cwik and Lucas Engelhardt, <a href="https://qjae.mises.org/article/93079.pdf">"Revisiting the Computation Problem"</a>.</li>
<li>Jan Philipp Dapprich, <a href="https://ideas.repec.org/a/taf/revpoe/v35y2023i4p1136-1156.html">"Optimal Planning with Consumer Feedback: A Simulation of a Socialist Economy"</a>, <i>Review of Political Economy</i>, 2023; <a href="https://link.springer.com/10.1007/s43253-022-00091-6">on non-circulating tokens</a>, 2022; with Dan Greenwood, <a href="https://westminsterresearch.westminster.ac.uk/download/9a880fc75c3050f2def2f72fa685b90c8d5db4734bef96d7801677306bed3e50/191339/17-1-art-4.pdf">on cybersocialism and the calculation debate</a>.</li>
<li>F. A. Hayek, "The Use of Knowledge in Society", <i>American Economic Review</i>, 1945. Ludwig von Mises, "Economic Calculation in the Socialist Commonwealth", 1920.</li>
<li>Alexander Bogdanov, <i>Essays in Tektology</i>, translated by George Gorelik, 1980.</li>
</ul>
"""


def build(B, CSS):
    dm = B.dm
    body = f"""<div class="dk-main">
<section class="ab-wrap cy-hero" style="padding-top: clamp(28px, 5vw, 64px)">
  <p class="dk-kick">{dm()}Analysis · The cybernetic plan · Theory{dm()}</p>
  <h1 class="dk-h1">Cybernetics, as one science</h1>
  <div class="cy-prose">{BODY}
  <p style="margin-top: 2em"><a href="/plan/" class="cy-btn" style="text-decoration: none">Run the engine built on it →</a></p>
  </div>
</section>
</div>"""
    out = B.page('Cybernetics, as one science · TIA', 'The laws of cybernetics joined into one field of study for a planned economy: feedback, labour time, requisite variety, the good regulator, recursion, duality, harmony and complexity.',
                 '/plan/theory/', body, css=B.ABOUT_CSS + CSS, script=False, active='Analysis')
    d = ROOT / 'plan' / 'theory'; d.mkdir(parents=True, exist_ok=True); (d / 'index.html').write_text(out, encoding='utf-8')
