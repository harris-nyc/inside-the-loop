"""Print every results table in the README, as Markdown, from the raw answers. Standard library only:  python3 code/tables.py"""
import collections, csv, gzip, json, re
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "data"
rows = lambda f: csv.DictReader(gzip.open(D / f, "rt"))
LOOPS, BENCH = (1, 2, 3, 4, 5, 6, 8, 10, 16), (1, 2, 3, 5, 10)


def load(f):
    out = collections.defaultdict(dict)
    for r in rows(f):
        r["ok"], r["conf"] = int(r["correct"]), float(r["p_predicted"]) / max(float(r["p_all_valid"]), 1e-9)
        out[r["id"]][int(r["loops"])] = r
    return out


def table(name, head, body):
    print(f"\n<!-- {name} -->\n| " + " | ".join(map(str, head)) + " |\n|" + "---|" * len(head))
    for r in body:
        print("| " + " | ".join(map(str, r)) + " |")


fmt = lambda x, d: f"{x + 1e-9:.{d}f}"  # halves round up
pct = lambda vs, p: fmt(100 * sum(v[p]["ok"] for v in vs) / len(vs), 0)
pct1 = lambda vs, p: fmt(100 * sum(v[p]["ok"] for v in vs) / len(vs), 1)
M, B = load("answers_main.csv.gz"), load("answers_benchmarks.csv.gz")
G = collections.defaultdict(list)
for v in list(M.values()) + list(B.values()):
    G[v[1]["task"], v[1]["format"], int(v[1]["steps"])].append(v)
pro = [v for v in B.values() if v[1]["task"].startswith("mmlupro")]

# MMLU-Pro
table("mmlupro", ["Loops", *BENCH], [
    ["Right (of 2,800)", *[f"{sum(v[p]['ok'] for v in pro):,}" for p in BENCH]],
    ["Right, %", *[pct1(pro, p) for p in BENCH]],
    ["Right and 90%+ sure", *[sum(v[p]["ok"] and v[p]["conf"] >= .9 for v in pro) for p in BENCH]],
    ["Wrong and 90%+ sure", *[sum(not v[p]["ok"] and v[p]["conf"] >= .9 for v in pro) for p in BENCH]]])
name = lambda t: t.split("_", 1)[1].replace("_", " ").capitalize().replace(" qa", " QA")
table("subjects", ["Subject, % right (200 each)", *BENCH], [[name(t), *[pct1(vs, p) for p in BENCH]] for (t, f, s), vs in sorted(G.items()) if t.startswith("mmlupro")])
bbh = [(t, vs) for (t, f, s), vs in sorted(G.items()) if t.startswith("bbh")]
table("bbh", ["Task, % right", "Questions", *BENCH], [[name(t), len(vs), *[pct1(vs, p) for p in BENCH]] for t, vs in bbh] +
      [["**Average of the 16 tasks**", sum(len(v) for _, v in bbh), *[f"**{sum(100 * sum(x[p]['ok'] for x in v) / len(v) for _, v in bbh) / len(bbh):.1f}**" for p in BENCH]]])

# lookup puzzles
for f in ("ordered", "both", "reversed"):
    table("heist-" + f, ["Steps", *[f"{p} loop" + "s" * (p > 1) for p in LOOPS]], [[k, *[pct(G["heist", f, k], p) for p in LOOPS]] for k in range(1, 9)])
table("flips", ["5 to 10 loops", "Steps", "Right at 5", "Right at 10", "Gained", "Lost"], [
    [{"ordered": "In order", "both": "Shuffled"}[f], k, *[sum(v[p]["ok"] for v in G["heist", f, k]) for p in (5, 10)],
     sum(v[10]["ok"] > v[5]["ok"] for v in G["heist", f, k]), sum(v[10]["ok"] < v[5]["ok"] for v in G["heist", f, k])] for f in ("ordered", "both") for k in range(4, 9)])

# every other task
n_opts = {}
for f in ("questions_main.jsonl.gz",):
    for l in gzip.open(D / f, "rt"):
        q = json.loads(l)
        n_opts[q["id"]] = len(q["candidates"])
label = dict(relay="Satellite rings (8 tables)", satellite="Satellite network (1 table)", org="Manager's manager", pynest="Python, 8 dictionaries", pydict="Python, 1 dictionary",
             pycalls="Python function calls", arith="Running arithmetic", cups="Ball swaps", liars="Truth-tellers and liars", memchain="Facts from memory, chained", factchain="Country facts, chained",
             facts="MMLU trivia subjects", popqa="PopQA obscure trivia")
table("other", ["Task", "Steps", "Questions", "Guessing", *LOOPS], [
    [label[t], s, len(vs), fmt(100 / n_opts[vs[0][1]["id"]], 0), *[pct(vs, p) for p in LOOPS]] for t in label for (tt, f, s), vs in sorted(G.items(), key=lambda x: x[0][2]) if tt == t])

# simulated dynamic looping
def rule(vs, ladder, th):
    st = [next(p for p in ladder if p == ladder[-1] or v[p]["conf"] >= th) for v in vs]
    return f"{100 * sum(v[p]['ok'] for v, p in zip(vs, st)) / len(vs):.1f}", f"{sum(st) / len(st):.2f}"


sets = [("Lookup puzzles, in order", [v for k in range(1, 9) for v in G["heist", "ordered", k]], (1, 2, 3, 4, 5)),
        ("Lookup puzzles, shuffled", [v for k in range(1, 9) for v in G["heist", "both", k]], (1, 2, 3, 4, 5)), ("MMLU-Pro", pro, (1, 2, 3, 5))]
table("dynamic", ["Questions", "Stop when", "% right", "Average loops", "Always 3", "Always 4", "Always 5"], [
    [n, f"{th * 100:.0f}% sure", *rule(vs, lad, th), pct1(vs, 3), pct1(vs, 4) if 4 in lad else "not run", pct1(vs, 5)] for n, vs, lad in sets for th in (.8, .9, .95)])
table("dynamic-steps", ["Puzzle steps", *range(1, 9)], [["Average loops used", *[rule(G["heist", "ordered", k], (1, 2, 3, 4, 5), .9)[1] for k in range(1, 9)]],
      ["% right", *[rule(G["heist", "ordered", k], (1, 2, 3, 4, 5), .9)[0] for k in range(1, 9)]], ["% right, always 4 loops", *[pct1(G["heist", "ordered", k], 4) for k in range(1, 9)]]])

# thinking on
T = collections.defaultdict(dict)
for r in rows("answers_thinking.csv.gz"):
    T[r["id"]][int(r["loops"])] = (int(r["correct"]), int(r["output_tokens"]), int(r["hit_16384_token_limit"]), r["subject"])
X = collections.defaultdict(dict)
for l in gzip.open(D / "thinking_text.jsonl.gz", "rt"):
    r = json.loads(l)
    X[r["id"]][r["loops"]] = r["text"]
th, TV = (1, 3, 5), list(T.values())
words = lambda w, p: f"{sum(len(re.findall(rf'\b{w}\b', x[p], re.I if w != 'Hmm' else 0)) for x in X.values()):,}"
med = lambda p: sorted(v[p][1] for v in TV)
table("thinking", ["Loops", *th], [
    ["Right (of 400)", *[sum(v[p][0] for v in TV) for p in th]], ["Right, %", *[fmt(sum(v[p][0] for v in TV) / 4, 1) for p in th]],
    ["Tokens written", *[f"{sum(v[p][1] for v in TV):,}" for p in th]], ["Tokens per right answer", *[f"{sum(v[p][1] for v in TV) / sum(v[p][0] for v in TV):,.0f}" for p in th]],
    ["Median tokens per question", *[f"{(med(p)[199] + med(p)[200]) / 2:,.0f}" for p in th]],
    ["Ran out of tokens", *[sum(v[p][2] for v in TV) for p in th]],
    *[[f'Times it wrote "{w}"', *[words(w, p) for p in th]] for w in ("Hmm", "wait", "actually")]])
table("thinking-subjects", ["Subject (80 each)", *[f"Right, {p} loop" + "s" * (p > 1) for p in th], *[f"Tokens, {p} loop" + "s" * (p > 1) for p in th]], [
    [s.replace("_", " ").capitalize(), *[sum(v[p][0] for v in TV if v[1][3] == s) for p in th], *[f"{sum(v[p][1] for v in TV if v[1][3] == s):,}" for p in th]] for s in sorted({v[1][3] for v in TV})])
cuts = (256, 512, 1024, 2048, 4096, 8192, 16384)
table("cutoffs", ["Right answers finished by token", *[f"{c:,}" for c in cuts]], [[f"{p} loop" + "s" * (p > 1), *[sum(v[p][0] and v[p][1] <= c for v in TV) for c in cuts]] for p in th])
both = [v for v in TV if not v[1][2] and not v[3][2]]
print(f"\nFinished at both 1 and 3 loops: {len(both)} questions, right {sum(v[1][0] for v in both)} and {sum(v[3][0] for v in both)}; tokens {sum(v[1][1] for v in both):,} and {sum(v[3][1] for v in both):,}")
new = [v for v in TV if v[3][0] and not v[1][0]]
print(f"Fixed from 1 to 3 loops: {len(new)}, of which {sum(v[1][2] for v in new)} had run out of tokens at 1 loop. Broken: {sum(v[1][0] and not v[3][0] for v in TV)}")

# cost
L = {int(r["loops"]): r for r in csv.DictReader(open(D / "latency_throughput.csv"))}
table("latency", ["Loops", *LOOPS], [["One short answer, ms (median)", *[f"{float(L[p]['one_request_median_ms']):.0f}" for p in LOOPS]], ["All 21,455 questions in batch, seconds", *[f"{float(L[p]['batch_seconds']):.0f}" for p in LOOPS]]])
C = {int(r["passes"]): r for r in csv.DictReader(open(D / "thinking_cost.csv"))}
table("cost", ["Thinking on, 400 questions", *[f"{p} loop" + "s" * (p > 1) for p in th]], [["Writing speed for one user, tokens/s", *[f"{float(C[p]['solo_tok_s']):.0f}" for p in th]],
      ["Whole batch, seconds", *[f"{float(C[p]['wall_s']):.0f}" for p in th]], ["GPU energy, kJ", *[f"{float(C[p]['energy_kj']):.0f}" for p in th]],
      ["GPU energy per right answer, J", *[f"{1000 * float(C[p]['energy_kj']) / sum(v[p][0] for v in TV):.0f}" for p in th]]])

# one worked example
i = "final-heist-ordered-k5-125"
P = next(json.loads(l) for l in gzip.open(D / "probabilities_main.jsonl.gz", "rt") if json.loads(l)["id"] == i)["p"]
table("example", ["Loops", *(1, 2, 3, 4, 5)], [[w, *[f"{100 * P[str(p)][w] / sum(P[str(p)].values()):.0f}%" for p in (1, 2, 3, 4, 5)]] for w in ("lamp", "radio")])
