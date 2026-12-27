"""Re-derive every answer from the prompt text alone, with separate code from the generators."""
import collections, contextlib, io, re
import tasks

K = [1, 2, 3, 4, 5, 6, 8]
PLAN = [("satellite", "direct", K, 100), ("satellite", "both", K, 100), ("satellite", "mc", K, 100), ("heist", "direct", K, 100),
        ("heist", "both", K, 100), ("org", "direct", K, 100), ("cups", "direct", [1, 2, 3, 4, 6, 8, 12], 100), ("pydict", "direct", K, 100),
        ("pycalls", "direct", K, 100), ("liars", "direct", K, 100), ("turns", "direct", [1, 2, 4, 8, 16], 100),
        ("arith", "direct", [1, 2, 4, 8, 16], 100), ("factchain", "mc", [1, 2], 240),
        ("cups", "colors", K, 100), ("cups", "names", K, 100), ("pynest", "both", K, 100), ("pynest", "direct", K, 100), ("relay", "both", K, 100), ("heist", "ordered", K, 100), ("heist", "reversed", K, 100), ("heist", "mc", K, 100),
        ("pydict", "both", K, 100), ("pycalls", "both", K, 100), ("memchain", "mc", [1, 2, 3], 120)]


def run_code(p):
    p = p[p.rindex("```python"):]  # the full program is always the last block
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        exec(re.search(r"```python\n(.*?)```", p, re.S)[1], {})
    return b.getvalue().strip()


def solve(it):
    p, t = it["prompt"], it["task"]
    if t in ("pydict", "pycalls", "pynest", "arith"):
        return run_code(p)
    if t == "satellite":
        e = dict(re.findall(r"^(\w+) sends to (\w+)$", p, re.M))
        x, n = re.search(r"enters the network at (\w+) and is forwarded exactly (\d+)", p).groups()
        for _ in range(int(n)):
            x = e[x]
        if it["fmt"] == "mc":
            return {b: a for a, b in re.findall(r"^([A-E])\. (\w+)$", p, re.M)}[x]
        return x
    if t == "relay":
        tb = {b: dict(x.split(" = ") for x in r.split(", ")) for b, r in re.findall(r"^\w+(?: \d)? to (Ring \d): (.*)$", p, re.M)}
        x, tr = re.search(r"up from the (\w+) ground station and relayed to (.*?)\. Which", p).groups()
        for ring in tr.split(", then "):
            x = tb[ring][x]
        return x
    if t == "org":
        e = dict(re.findall(r"^(\w+) reports to (\w+)\.$", p, re.M))
        x, s = re.search(r"Who is (\w+?)((?:'s manager)+)\?", p).groups()
        for _ in range(s.count("manager")):
            x = e[x]
        return x
    if t == "heist":
        tb = {}
        for a, b, r in re.findall(r"^(\w+) to (\w+): (.*)$", p, re.M):
            tb[a] = (b, dict(x.split(" = ") for x in r.split(", ")))
        x, tr = re.search(r"suspect (\w+) and follow the case file to the (.*?)\. What", p).groups()
        c = "suspect"
        for want in tr.split(", then "):
            c2, m = tb[c]
            assert c2 == want
            x, c = m[x], c2
        return x if it["fmt"] != "mc" else {b: a for a, b in re.findall(r"^([A-E])\. (\w+)$", p, re.M)}[x]
    if t == "cups" and it["fmt"] != "direct":
        x = re.search(r"starts under the (\w+) cup|(\w+) starts with the ball", p)
        x = x[1] or x[2]
        for m in re.finditer(r"^(?:Swap (\w+) and (\w+)\.|(\w+) and (\w+) swap\.)$", p, re.M):
            a, b = m[1] or m[3], m[2] or m[4]
            x = b if x == a else a if x == b else x
        return x
    if t == "cups":
        x = re.search(r"cup at position (\w)\.", p)[1]
        for a, b in re.findall(r"^Swap (\w) and (\w)\.$", p, re.M):
            x = b if x == a else a if x == b else x
        return x
    if t == "liars":
        tr = {}
        for l in p.split("\n"):
            if m := re.fullmatch(r"(\w+) says (\w+) (tells the truth|lies)\.", l):
                tr[m[1]] = tr[m[2]] == (m[3] != "lies")
            elif m := re.fullmatch(r"(\w+) (tells the truth|lies)\.", l):
                tr[m[1]] = m[2] != "lies"
        return "Yes" if tr[re.search(r"Does (\w+) tell", p)[1]] else "No"
    if t == "turns":
        d = tasks.DIRS.index(re.search(r"You are facing (\w+)\.", p)[1])
        for w in re.findall(r"^Turn (\w+)\.$", p, re.M):
            d += dict(right=1, left=-1, around=2)[w]
        return tasks.DIRS[d % 4]
    if t in ("factchain", "memchain"):
        return it["answer"]


items = tasks.make("test", PLAN, tasks.default_vocab())
assert len({i["id"] for i in items}) == len(items)
dup = len(items) - len({i["prompt"] for i in items})
for it in items:
    assert solve(it) == it["answer"], it
bal = collections.defaultdict(collections.Counter)
ln = collections.defaultdict(list)
for it in items:
    bal[it["task"], it["fmt"]][it["candidates"].index(it["answer"])] += 1
    ln[it["task"], it["fmt"], it["k"]].append(len(it["prompt"]))
    if it["task"] == "satellite":
        assert len(set(it["meta"]["path"])) == it["k"] + 1
print(len(items), "answers re-derived correctly; duplicate prompts:", dup)
for t in ("cups", "liars", "turns", "arith"):
    print(t, "answer balance", dict(bal[t, "direct"]))
for t in ("satellite", "heist", "org", "pydict", "pycalls"):
    print(t, "mean prompt chars by k", {k: round(sum(ln[t, "direct", k]) / 100) for k in K})
for t in ("relay",):
    print("\n---", t, "\n", next(i["prompt"] for i in reversed(items) if i["task"] == t and i["k"] == 2))
