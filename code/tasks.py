"""Question generators for Inside the Loop.

Every question has one correct answer computed by code, and the answer is a single
word/letter/digit that the runner checks is exactly one token.

Item fields: id, task, fmt, k (dependent steps), prompt, candidates, answer, meta.
Difficulty k never changes how much information is in the prompt, except where the
task is inherently a sequence of operations (cups, turns, arith, liars).
"""
import random

STARS = """Mars Venus Saturn Pluto Titan Apollo Orion Atlas Nova Luna Comet Falcon Eagle Phoenix Dragon
Hunter Ranger Scout Pioneer Voyager Mercury Jupiter Neptune Star Sky Moon Sun Cloud Storm Thunder Echo Delta
Alpha Beta Gamma Omega Sigma Zero Prime Spirit Arrow Shadow Flash Spark Frost Ember Raven Hawk Wolf Tiger""".split()
PEOPLE = """Alice Ben Carl Diana Emma Frank Grace Henry Ivan Jack Kate Leo Maria Nick Oscar Paul Rachel Sam Tom
Victor Wendy Adam Bella Chris David Eric Fiona George Helen Jane Kevin Laura Mark Nancy Peter Rose Steve Tina""".split()
SERVICES = """auth cache billing gateway storage search queue email users orders payment proxy router worker logs
metrics session config index media report token event stream build deploy backup monitor scheduler catalog""".split()
HEIST = [
    ("suspect", PEOPLE),
    ("city", """Paris London Tokyo Rome Madrid Berlin Cairo Sydney Dublin Vienna Boston Miami Chicago Dallas Houston Seattle
Denver Atlanta Moscow Delhi Beijing Toronto Athens Milan""".split()),
    ("color", "red blue green yellow black white orange purple pink brown gray gold".split()),
    ("animal", """lion bear wolf snake horse eagle shark tiger rabbit mouse sheep duck cat dog fox pig cow bird frog deer goat
monkey elephant rat bull""".split()),
    ("food", """apple bread cheese rice corn egg cake honey butter sugar salt pizza coffee tea milk soup potato tomato lemon
chocolate""".split()),
    ("object", "key book phone lamp clock mirror knife box ring coin map camera bottle hat bag radio".split()),
    ("vehicle", "train boat truck plane taxi bus bike ship van car tractor rocket".split()),
    ("country", "France Spain Japan China India Brazil Canada Mexico Egypt Italy Germany Russia Greece Sweden".split()),
    ("month", "January February March April May June July August September October November December".split()),
]
DIRS = ["North", "East", "South", "West"]
ORD = {1: "one connection", 2: "two connections", 3: "three connections", 4: "four connections", 5: "five connections",
       6: "six connections", 7: "seven connections", 8: "eight connections", 10: "ten connections"}
ONLY = "Reply with only the answer, nothing else."
LET = "ABCDE"


def _mk(task, fmt, k, prompt, cands, ans, **meta):
    assert ans in cands and len(set(cands)) == len(cands), (task, k, ans, cands)
    return dict(task=task, fmt=fmt, k=k, prompt=prompt, candidates=list(cands), answer=ans, meta=meta)


def _options(rng, ans, pool, idx):
    """Five options; correct letter cycles with idx so positions are exactly balanced."""
    wrong = rng.sample([p for p in pool if p != ans], 4)
    pos = idx % 5
    opts = wrong[:pos] + [ans] + wrong[pos:]
    return opts, LET[pos]


def satellite(rng, k, idx, V, fmt="direct", n=20):
    """Pointer chasing on one random cycle through all n satellites (so no short loops, every
    satellite sends once and receives once, and the prompt is the same size for every k)."""
    cyc = rng.sample(V["STARS"], n)
    nxt = {cyc[i]: cyc[(i + 1) % n] for i in range(n)}
    path = cyc[:k + 1]
    lines = [f"{a} sends to {b}" for a, b in nxt.items()]
    rng.shuffle(lines)
    q = (f"A message enters the network at {path[0]} and is forwarded exactly {k} time{'s' if k > 1 else ''}. "
         f"Which satellite has it now?")
    body = "Satellite network:\n" + "\n".join(lines)
    meta = dict(path=path, edges=nxt)
    if fmt == "mc":
        opts, lab = _options(rng, path[k], [c for c in cyc if c != path[0]], idx)
        ot = "\n".join(f"{l}. {o}" for l, o in zip(LET, opts))
        return _mk("satellite", fmt, k, f"{body}\n\n{q}\n{ot}\n\nReply with only one letter.", LET, lab, options=opts, **meta)
    pre = f"{q}\n\n" if fmt == "both" else ""
    return _mk("satellite", fmt, k, f"{pre}{body}\n\n{q} {ONLY}", cyc, path[k], **meta)


def heist(rng, k, idx, V, fmt="direct", m=8):
    """Multi-table lookup: always 8 tables; the question needs the first k."""
    vals, used = [], set()
    for name, pool in V["HEIST"]:
        p = [w for w in pool if w not in used]
        pick = rng.sample(p, m)
        used |= set(pick)
        vals.append((name, pick))
    tabs, maps = [], []
    for (an, av), (bn, bv) in zip(vals, vals[1:]):
        t = bv[:]
        rng.shuffle(t)
        mp = dict(zip(av, t))
        maps.append(mp)
        items = list(mp.items())
        rng.shuffle(items)
        tabs.append(f"{an} to {bn}: " + ", ".join(f"{a} = {b}" for a, b in items))
    order = list(range(8))
    if fmt == "reversed":  # last table first, so nothing can be solved while reading left to right
        order.reverse()
    elif fmt != "ordered":
        rng.shuffle(order)
    path = [rng.choice(vals[0][1])]
    for i in range(k):
        path.append(maps[i][path[-1]])
    trail = ", then ".join(vals[i + 1][0] for i in range(k))
    q = f"Start with the suspect {path[0]} and follow the case file to the {trail}. What is the {vals[k][0]}?"
    body = "Case file:\n" + "\n".join(tabs[i] for i in order)
    if fmt == "mc":
        opts, lab = _options(rng, path[-1], vals[k][1], idx)
        ot = "\n".join(f"{l}. {o}" for l, o in zip(LET, opts))
        return _mk("heist", fmt, k, f"{q}\n\n{body}\n\n{q}\n{ot}\n\nReply with only one letter.", LET, lab, options=opts, path=path, maps=maps)
    pre = "" if fmt == "direct" else f"{q}\n\n"
    return _mk("heist", fmt, k, f"{pre}{body}\n\n{q} {ONLY}", vals[k][1], path[-1], path=path, maps=maps)


def org(rng, k, idx, V, fmt="direct", n=20):
    """Org chart in plain English. A 12-long management chain plus others reporting into it."""
    ppl = rng.sample(V["PEOPLE"], n)
    L = 12
    boss = {ppl[i]: ppl[i + 1] for i in range(L - 1)}
    for p in ppl[L:]:
        boss[p] = rng.choice([x for x in ppl[1:L]])
    s = rng.randrange(0, L - k)
    path = ppl[s:s + k + 1]
    lines = [f"{a} reports to {b}." for a, b in boss.items()]
    rng.shuffle(lines)
    q = f"Who is {path[0]}" + "'s manager" * k + "?"
    body = "\n".join(lines)
    pre = f"{q}\n\n" if fmt == "both" else ""
    return _mk("org", fmt, k, f"{pre}{body}\n\n{q} {ONLY}", ppl, path[-1], path=path, edges=boss)


def cups(rng, k, idx, V, fmt="direct"):
    """Ball under one of 5 cups. k = swaps that move the ball; k more swaps are decoys (2k total).
    The ball never ends where it started, so 'nothing happened' is never right."""
    target = LET[idx % 5]
    while True:
        start = rng.choice([c for c in LET if c != target])
        kinds = [1] * k + [0] * k
        rng.shuffle(kinds)
        pos, swaps, track, prev = start, [], [start], None
        for mv in kinds:
            for _ in range(50):
                if mv:
                    a, b = pos, rng.choice([c for c in LET if c != pos])
                else:
                    a, b = rng.sample([c for c in LET if c != pos], 2)
                if {a, b} != prev:
                    break
            prev = {a, b}
            if rng.random() < .5:
                a, b = b, a
            swaps.append((a, b))
            pos = b if pos == a else a if pos == b else pos
            track.append(pos)
        if pos == target:
            break
    meta = dict(start=start, swaps=swaps, track=track)
    if fmt == "direct":
        txt = "\n".join(f"Swap {a} and {b}." for a, b in swaps)
        p = (f"Five cups stand at positions A, B, C, D and E. The ball is under the cup at position {start}. "
             f"Each swap exchanges the cups at two positions.\n\n{txt}\n\nWhich position is the ball in now? Reply with only one letter.")
        return _mk("cups", fmt, k, p, LET, target, **meta)
    ws = rng.sample(V["HEIST"][2][1] if fmt == "colors" else V["PEOPLE"], 5)
    m = dict(zip(LET, ws))
    ends = [m[c] for c in LET]
    if fmt == "colors":
        q = "Which cup is the ball under at the end?"
        intro = f"Five cups: {', '.join(ends)}. The ball starts under the {m[start]} cup. Each move swaps what is under two cups."
        txt = "\n".join(f"Swap {m[a]} and {m[b]}." for a, b in swaps)
    else:
        q = "Who has the ball at the end?"
        intro = f"{', '.join(ends)} are playing a game. {m[start]} starts with the ball. In each move two players swap whatever they are holding."
        txt = "\n".join(f"{m[a]} and {m[b]} swap." for a, b in swaps)
    return _mk("cups", fmt, k, f"{q}\n\n{intro}\n\n{txt}\n\n{q} {ONLY}", ends, m[target], names=m, **meta)


def pydict(rng, k, idx, V, fmt="direct", n=16):
    cyc = rng.sample(V["SERVICES"], n)
    nxt = {cyc[i]: cyc[(i + 1) % n] for i in range(n)}
    items = list(nxt.items())
    rng.shuffle(items)
    var, tab = rng.choice([("service", "routes"), ("node", "next_hop"), ("target", "depends_on"), ("step", "calls")])
    code = (f"{tab} = {{\n" + "".join(f'    "{a}": "{b}",\n' for a, b in items) + "}\n\n"
            f'{var} = "{cyc[0]}"\nfor _ in range({k}):\n    {var} = {tab}[{var}]\n\nprint({var})')
    pre = "What does this program print?\n\n" if fmt == "both" else ""
    return _mk("pydict", fmt, k, f"{pre}```python\n{code}\n```\n\nWhat does this program print? {ONLY}", cyc, cyc[k],
               path=cyc[:k + 1], code=code)


def pycalls(rng, k, idx, V, fmt="direct", n=20):
    """Function call chains. 20 functions in 5 chains, each ending in a different returned word."""
    rest = n - k
    while True:
        cuts = sorted(rng.sample(range(1, rest), 3))
        lens = [b - a for a, b in zip([0] + cuts, cuts + [rest])]
        if max(lens) <= 10:
            break
    names = rng.sample(V["SERVICES"], n)
    lits = rng.sample(V["HEIST"][1][1], 5)
    defs, i, first = [], 0, None
    for c, ln in enumerate([k] + lens):
        ch = names[i:i + ln]
        i += ln
        if c == 0:
            first = ch
        for j, f in enumerate(ch):
            body = f"{ch[j + 1]}()" if j + 1 < ln else f'"{lits[c]}"'
            defs.append(f"def {f}(): return {body}")
    rng.shuffle(defs)
    code = "\n".join(defs) + f"\n\nprint({first[0]}())"
    pre = f"What does {first[0]}() return?\n\n" if fmt == "both" else ""
    return _mk("pycalls", fmt, k, f"{pre}```python\n{code}\n```\n\nWhat does this program print? {ONLY}", lits, lits[0],
               path=first + [lits[0]], code=code)


def liars(rng, k, idx, V, fmt="direct"):
    """Truth-teller chain, sentences in order. Yes/No, so guessing scores 50%."""
    want = idx % 2 == 0
    while True:
        ppl = rng.sample(V["PEOPLE"], k + 1)
        t = [rng.random() < .5]
        lines = [f"{ppl[0]} {'tells the truth' if t[0] else 'lies'}."]
        for i in range(1, k + 1):
            says = rng.random() < .5
            t.append(says == t[-1])
            lines.append(f"{ppl[i]} says {ppl[i - 1]} {'tells the truth' if says else 'lies'}.")
        if t[-1] == want:
            break
    p = ("Each person either always tells the truth or always lies.\n\n" + "\n".join(lines) +
         f"\n\nDoes {ppl[-1]} tell the truth? Reply with only Yes or No.")
    return _mk("liars", fmt, k, p, ["Yes", "No"], "Yes" if want else "No", people=ppl, truth=t, lines=lines)


def turns(rng, k, idx, V, fmt="direct"):
    want = idx % 4
    while True:
        h0 = rng.randrange(4)
        h, hist, mv = h0, [h0], []
        for _ in range(k):
            d, w = rng.choice([(1, "Turn right."), (3, "Turn left."), (2, "Turn around.")])
            h = (h + d) % 4
            mv.append(w)
            hist.append(h)
        if h == want:
            break
    p = (f"You are facing {DIRS[h0]}.\n" + "\n".join(mv) +
         "\n\nWhich direction are you facing now? Reply with only North, East, South or West.")
    return _mk("turns", fmt, k, p, DIRS, DIRS[want], moves=mv, hist=[DIRS[x] for x in hist])


def arith(rng, k, idx, V, fmt="direct"):
    want = idx % 10
    while True:
        x = rng.randrange(10)
        hist, lines = [x], [f"x = {x}"]
        for _ in range(k):
            opts = [(s, d) for d in range(1, 10) for s in (1, -1) if 0 <= x + s * d <= 9]
            s, d = rng.choice(opts)
            x += s * d
            hist.append(x)
            lines.append(f"x = x {'+' if s > 0 else '-'} {d}")
        if x == want:
            break
    p = "```python\n" + "\n".join(lines) + f"\nprint(x)\n```\n\nWhat does this program print? {ONLY}"
    return _mk("arith", fmt, k, p, [str(i) for i in range(10)], str(want), hist=hist)


# country, capital, currency, internet domain
COUNTRIES = [r.split("|") for r in """Thailand|Bangkok|baht|.th
Japan|Tokyo|yen|.jp
Poland|Warsaw|zloty|.pl
Hungary|Budapest|forint|.hu
Vietnam|Hanoi|dong|.vn
South Korea|Seoul|won|.kr
Israel|Jerusalem|shekel|.il
Turkey|Ankara|lira|.tr
Brazil|Brasilia|real|.br
Peru|Lima|sol|.pe
Kenya|Nairobi|Kenyan shilling|.ke
Nigeria|Abuja|naira|.ng
Ghana|Accra|cedi|.gh
Ethiopia|Addis Ababa|birr|.et
Bangladesh|Dhaka|taka|.bd
Malaysia|Kuala Lumpur|ringgit|.my
Ukraine|Kyiv|hryvnia|.ua
Romania|Bucharest|leu|.ro
Czech Republic|Prague|koruna|.cz
Saudi Arabia|Riyadh|riyal|.sa
South Africa|Pretoria|rand|.za
Mongolia|Ulaanbaatar|tugrik|.mn
Georgia|Tbilisi|lari|.ge
Armenia|Yerevan|dram|.am
Kazakhstan|Astana|tenge|.kz
Myanmar|Naypyidaw|kyat|.mm
Laos|Vientiane|kip|.la
Cambodia|Phnom Penh|riel|.kh
Morocco|Rabat|Moroccan dirham|.ma
Iceland|Reykjavik|Icelandic krona|.is
Guatemala|Guatemala City|quetzal|.gt
Honduras|Tegucigalpa|lempira|.hn
Costa Rica|San Jose|colon|.cr
Paraguay|Asuncion|guarani|.py
Botswana|Gaborone|pula|.bw
Zambia|Lusaka|Zambian kwacha|.zm
Angola|Luanda|Angolan kwanza|.ao
Albania|Tirana|lek|.al
Bulgaria|Sofia|lev|.bg
Azerbaijan|Baku|manat|.az""".split("\n")]


def factchain(rng, k, idx, V, fmt="mc"):
    """Real-world facts. k=1 asks one fact directly; k=2 needs a second fact to find the country first."""
    kinds = [(1, 2), (1, 3), (2, 1), (2, 3), (3, 1), (3, 2)]
    nm = {1: "capital", 2: "currency", 3: "internet domain"}
    c = COUNTRIES[(idx // len(kinds)) % len(COUNTRIES)]
    a, b = kinds[idx % len(kinds)]
    q = (f"What is the {nm[b]} of {c[0]}?" if k == 1 else
         f"What is the {nm[b]} of the country whose {nm[a]} is {c[a]}?")
    opts, lab = _options(rng, c[b], [r[b] for r in COUNTRIES], rng.randrange(5))
    ot = "\n".join(f"{l}. {o}" for l, o in zip(LET, opts))
    return _mk("factchain", fmt, k, f"{q}\n{ot}\n\nReply with only one letter.", LET, lab, options=opts, country=c[0], kind=[a, b])


def _tables(rng, V, m=8):
    """Nine categories of m unique words and a random one-to-one map from each category to the next."""
    vals, used = [], set()
    for name, pool in V["HEIST"]:
        pick = rng.sample([w for w in pool if w not in used], m)
        used |= set(pick)
        vals.append((name, pick))
    maps = []
    for (_, av), (_, bv) in zip(vals, vals[1:]):
        t = bv[:]
        rng.shuffle(t)
        maps.append(dict(zip(av, t)))
    return vals, maps


def pynest(rng, k, idx, V, fmt="both", m=8):
    """Python with 8 dictionaries; the printed expression chains the first k of them."""
    vals, maps = _tables(rng, V, m)
    path = [rng.choice(vals[0][1])]
    for i in range(k):
        path.append(maps[i][path[-1]])
    nm = [f"{vals[i][0]}_to_{vals[i + 1][0]}" for i in range(8)]
    lines = []
    for i in range(8):
        it = list(maps[i].items())
        rng.shuffle(it)
        lines.append(f"{nm[i]} = {{" + ", ".join(f'"{a}": "{b}"' for a, b in it) + "}")
    rng.shuffle(lines)
    body = [f'x = "{path[0]}"'] + [f"x = {nm[i]}[x]" for i in range(k)] + ["print(x)"]
    use = "\n".join(body)
    code = "\n".join(lines) + "\n\n" + use
    pre = f"What will this code print, given the dictionaries below?\n```python\n{use}\n```\n\n" if fmt == "both" else ""
    return _mk("pynest", fmt, k, f"{pre}```python\n{code}\n```\n\nWhat does this program print? {ONLY}", vals[k][1], path[-1],
               path=path, maps=maps, code=code)


def relay(rng, k, idx, V, fmt="both", m=8):
    """Satellite routing across rings: ground station -> Ring 1 -> ... -> Ring 8, one lookup table per link."""
    V2 = dict(HEIST=V["HEIST"][1:] + [V["HEIST"][0]])
    vals, maps = _tables(rng, V2, m)
    path = [rng.choice(vals[0][1])]
    for i in range(k):
        path.append(maps[i][path[-1]])
    nm = ["Ground"] + [f"Ring {i}" for i in range(1, 9)]
    tabs = []
    for i in range(8):
        it = list(maps[i].items())
        rng.shuffle(it)
        tabs.append(f"{nm[i]} to {nm[i + 1]}: " + ", ".join(f"{a} = {b}" for a, b in it))
    rng.shuffle(tabs)
    q = (f"A message is sent up from the {path[0]} ground station and relayed to " + ", then ".join(nm[1:k + 1]) +
         f". Which {nm[k]} satellite has it now?")
    body = "Satellite links:\n" + "\n".join(tabs)
    pre = f"{q}\n\n" if fmt == "both" else ""
    return _mk("relay", fmt, k, f"{pre}{body}\n\n{q} {ONLY}", vals[k][1], path[-1], path=path, maps=maps)


# work, creator (as in "Who created ..."), creator's birthplace by modern borders, its capital
WORKS = [r.split("|") for r in """the novel Don Quixote|Miguel de Cervantes|Spain|Madrid
the novel War and Peace|Leo Tolstoy|Russia|Moscow
the poem The Divine Comedy|Dante Alighieri|Italy|Rome
the play Faust|Johann Wolfgang von Goethe|Germany|Berlin
the novel One Hundred Years of Solitude|Gabriel Garcia Marquez|Colombia|Bogota
the novel Les Miserables|Victor Hugo|France|Paris
the story The Metamorphosis|Franz Kafka|Czech Republic|Prague
the novel The Alchemist|Paulo Coelho|Brazil|Brasilia
the children's book Pippi Longstocking|Astrid Lindgren|Sweden|Stockholm
the play A Doll's House|Henrik Ibsen|Norway|Oslo
the fairy tale The Little Mermaid|Hans Christian Andersen|Denmark|Copenhagen
the novel Ulysses|James Joyce|Ireland|Dublin
the painting The Scream|Edvard Munch|Norway|Oslo
the painting Guernica|Pablo Picasso|Spain|Madrid
the painting The Starry Night|Vincent van Gogh|Netherlands|Amsterdam
the painting Mona Lisa|Leonardo da Vinci|Italy|Rome
the Water Lilies paintings|Claude Monet|France|Paris
the painting The Night Watch|Rembrandt|Netherlands|Amsterdam
the ballet Swan Lake|Pyotr Tchaikovsky|Russia|Moscow
the opera The Magic Flute|Wolfgang Amadeus Mozart|Austria|Vienna
the violin concertos The Four Seasons|Antonio Vivaldi|Italy|Rome
the novel Things Fall Apart|Chinua Achebe|Nigeria|Abuja
the novel My Name Is Red|Orhan Pamuk|Turkey|Ankara
the novel Norwegian Wood|Haruki Murakami|Japan|Tokyo
the novel The Handmaid's Tale|Margaret Atwood|Canada|Ottawa
the painting The Two Fridas|Frida Kahlo|Mexico|Mexico City
the tone poem Finlandia|Jean Sibelius|Finland|Helsinki
the painting The Kiss with gold leaf|Gustav Klimt|Austria|Vienna
the painting The Persistence of Memory|Salvador Dali|Spain|Madrid
the novel Crime and Punishment|Fyodor Dostoevsky|Russia|Moscow
the book The Little Prince|Antoine de Saint-Exupery|France|Paris
the novel The Girl with the Dragon Tattoo|Stieg Larsson|Sweden|Stockholm
the story collection Ficciones|Jorge Luis Borges|Argentina|Buenos Aires
the poetry collection Gitanjali|Rabindranath Tagore|India|New Delhi
the novel The Kite Runner|Khaled Hosseini|Afghanistan|Kabul
the poetry book Twenty Love Poems and a Song of Despair|Pablo Neruda|Chile|Santiago
the novel Zorba the Greek|Nikos Kazantzakis|Greece|Athens
the New World Symphony|Antonin Dvorak|Czech Republic|Prague
the novel The Unbearable Lightness of Being|Milan Kundera|Czech Republic|Prague
the opera Carmen|Georges Bizet|France|Paris""".split("\n")]


def memchain(rng, k, idx, V, fmt="mc"):
    """Chains of real facts, nothing given in the prompt: work -> creator -> birth country -> capital."""
    w = WORKS[idx % len(WORKS)]
    q = [f"Who created {w[0]}?", f"In which present-day country was the creator of {w[0]} born?",
         f"What is the capital of the present-day country where the creator of {w[0]} was born?"][k - 1]
    opts, lab = _options(rng, w[k], sorted({r[k] for r in WORKS}), rng.randrange(5))
    ot = "\n".join(f"{l}. {o}" for l, o in zip(LET, opts))
    return _mk("memchain", fmt, k, f"{q}\n{ot}\n\nReply with only one letter.", LET, lab, options=opts, chain=w)


GEN = dict(relay=relay, satellite=satellite, heist=heist, org=org, cups=cups, pydict=pydict, pycalls=pycalls,
           pynest=pynest, liars=liars, turns=turns, arith=arith,
           factchain=factchain, memchain=memchain)


def default_vocab():
    return dict(STARS=STARS, PEOPLE=PEOPLE, SERVICES=SERVICES, HEIST=HEIST)


def filter_vocab(is_single):
    """Keep only words that are exactly one token when written as the answer."""
    f = lambda ws: [w for w in dict.fromkeys(ws) if is_single(w)]
    return dict(STARS=f(STARS), PEOPLE=f(PEOPLE), SERVICES=f(SERVICES), HEIST=[(n, f(p)) for n, p in HEIST])


def make(split, plan, V, avoid=()):
    """plan: list of (task, fmt, ks, n). Seeds include the split name, so pilot and final never share questions."""
    out, seen = [], set(avoid)
    for task, fmt, ks, n in plan:
        for k in ks:
            for i in range(n):
                for attempt in range(200):  # redraw repeats; tiny question spaces may run out, then skip
                    rng = random.Random(f"{split}|{task}|{fmt}|{k}|{i}|{attempt}")
                    it = GEN[task](rng, k, i, V, fmt)
                    if it["prompt"] not in seen:
                        break
                else:
                    continue
                seen.add(it["prompt"])
                it["id"] = f"{split}-{task}-{fmt}-k{k}-{i}"
                out.append(it)
    return out
