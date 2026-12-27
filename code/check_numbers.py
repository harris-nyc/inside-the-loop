"""Recompute the main numbers in the README from the raw answers. Standard library only:  python3 code/check_numbers.py"""
import collections, csv, gzip, json, re
from pathlib import Path

D = Path(__file__).resolve().parents[1] / "data"
rows = lambda f: csv.DictReader(gzip.open(D / f, "rt"))


def load(f):
    out = collections.defaultdict(dict)
    for r in rows(f):
        r["ok"] = int(r["correct"])
        r["sure"] = float(r["p_predicted"]) >= .9 * float(r["p_all_valid"]) > 0
        out[r["id"]][int(r["loops"])] = r
    return out


M, B = load("answers_main.csv.gz"), load("answers_benchmarks.csv.gz")
T = collections.defaultdict(dict)
for r in rows("answers_thinking.csv.gz"):
    T[r["id"]][int(r["loops"])] = (int(r["correct"]), int(r["output_tokens"]), int(r["hit_16384_token_limit"]), r["subject"])


def show(name, got, want):
    print(("ok   " if got == want else "DIFF ") + name, got)
    assert got == want, (name, want)


pro = [v for v in B.values() if v[1]["task"].startswith("mmlupro")]
show("MMLU-Pro right, 1/2/3/5/10 loops (of 2,800)", [sum(v[p]["ok"] for v in pro) for p in (1, 2, 3, 5, 10)], [1223, 1402, 1483, 1509, 1508])
show("  right and 90%+ sure", [sum(v[p]["ok"] and v[p]["sure"] for v in pro) for p in (1, 2, 3, 5, 10)], [505, 790, 902, 958, 955])
show("  wrong and 90%+ sure, 1/3 loops", [sum(not v[p]["ok"] and v[p]["sure"] for v in pro) for p in (1, 3)], [108, 162])
show("  1 to 3 loops: fixed, broken", [sum(v[3]["ok"] > v[1]["ok"] for v in pro), sum(v[3]["ok"] < v[1]["ok"] for v in pro)], [363, 103])
by = collections.Counter()
for v in pro:
    by[v[1]["task"]] += v[3]["ok"] - v[1]["ok"]
show("  subjects that improved, of 14", sum(x > 0 for x in by.values()), 14)


def heist(fmt, k):
    return [v for v in M.values() if v[1]["task"] == "heist" and v[1]["format"] == fmt and int(v[1]["steps"]) == k]


show("5-step puzzles in order, 1/2/3/4/5 loops (of 300)", [sum(v[p]["ok"] for v in heist("ordered", 5)) for p in (1, 2, 3, 4, 5)], [37, 60, 184, 232, 269])
show("5-step puzzles shuffled, 3/5 loops (of 300)", [sum(v[p]["ok"] for v in heist("both", 5)) for p in (3, 5)], [95, 99])
show("4-step puzzles shuffled, 1/2/3/5/10/16 loops (of 300)", [sum(v[p]["ok"] for v in heist("both", 4)) for p in (1, 2, 3, 5, 10, 16)], [65, 83, 236, 251, 221, 213])
show("  5 to 16 loops: gained, lost", [sum(v[16]["ok"] > v[5]["ok"] for v in heist("both", 4)), sum(v[16]["ok"] < v[5]["ok"] for v in heist("both", 4))], [3, 41])
lost = [v for v in heist("both", 4) if v[5]["ok"] > v[10]["ok"]]
show("  lost from 5 to 10 loops, and how many went back to their 2-loop answer", [len(lost), sum(v[10]["predicted"] == v[2]["predicted"] for v in lost)], [32, 17])
show("8-step puzzles in order, 5/10 loops (of 300)", [sum(v[p]["ok"] for v in heist("ordered", 8)) for p in (5, 10)], [59, 122])

show("  right at 10 loops but wrong at every loop count from 1 to 5", sum(v[10]["ok"] and not any(v[p]["ok"] for p in range(1, 6)) for v in heist("ordered", 8)), 52)
liars = [v for v in M.values() if v[1]["task"] == "liars" and v[1]["steps"] == "1"]
show("1-step truth-teller puzzles, 3/10 loops (of 200)", [len(liars)] + [sum(v[p]["ok"] for v in liars) for p in (3, 10)], [200, 200, 162])


def stop(v, ladder=(1, 2, 3, 4, 5)):  # simulated dynamic looping: stop at the first loop count that is 90%+ sure
    return next(p for p in ladder if p == ladder[-1] or v[p]["sure"])


avg = lambda vs: round(sum(map(stop, vs)) / len(vs), 1)
show("dynamic looping, average loops for 1..8-step puzzles", [avg(heist("ordered", k)) for k in range(1, 9)], [1.5, 1.8, 2.1, 2.9, 4.1, 4.5, 4.8, 4.6])
for name, vs, want in (("in order", [v for k in range(1, 9) for v in heist("ordered", k)], [71.2, 3.26, 64.1, 68.7, 73.8]),
                       ("shuffled", [v for k in range(1, 9) for v in heist("both", k)], [56.6, 3.43, 56.4, 56.4, 57.2])):
    pct = lambda x: round(100 * x / len(vs), 1)
    show(f"  puzzles {name}: dynamic %, its average loops, then fixed 3/4/5 loops %", [pct(sum(v[stop(v)]["ok"] for v in vs)), round(sum(map(stop, vs)) / len(vs), 2)] + [pct(sum(v[p]["ok"] for v in vs)) for p in (3, 4, 5)], want)
lad = (1, 2, 3, 5)
show("  MMLU-Pro: dynamic %, its average loops, then fixed 3 loops %", [round(100 * sum(v[stop(v, lad)]["ok"] for v in pro) / 2800, 1), round(sum(stop(v, lad) for v in pro) / 2800, 2), round(100 * sum(v[3]["ok"] for v in pro) / 2800, 1)], [53.4, 3.58, 53.0])

show("thinking on, right at 1/3/5 loops (of 400)", [sum(v[p][0] for v in T.values()) for p in (1, 3, 5)], [294, 345, 351])
show("  total tokens written", [sum(v[p][1] for v in T.values()) for p in (1, 3, 5)], [1898826, 1129273, 1026091])
show("  hit the token limit", [sum(v[p][2] for v in T.values()) for p in (1, 3, 5)], [81, 27, 21])
kj = {int(r["passes"]): float(r["energy_kj"]) for r in csv.DictReader(open(D / "thinking_cost.csv"))}
show("  GPU energy for the 400 questions, 3 loops vs 1 (%)", round(100 * (kj[3] / kj[1] - 1)), 28)
cs = [v for v in T.values() if v[1][3] == "computer_science"]
show("  computer science, right at 1/3/5 loops (of 80)", [sum(v[p][0] for v in cs) for p in (1, 3, 5)], [57, 67, 72])
show("  computer science, tokens written", [sum(v[p][1] for v in cs) for p in (1, 3, 5)], [350396, 188857, 140245])
X = collections.defaultdict(dict)
for line in gzip.open(D / "thinking_text.jsonl.gz", "rt"):
    r = json.loads(line)
    X[r["id"]][r["loops"]] = r["text"]
show('  times it wrote "Hmm", 1/3/5 loops', [sum(len(re.findall(r"\bHmm\b", v[p])) for v in X.values()) for p in (1, 3, 5)], [2496, 495, 468])
q = "mmlupro-11727"
show(f"  question {q}: right answer t^4/12 written at 1 loop", X[q][1].count("t^4/12"), 910)
show("    right, tokens, hit the limit at 1 loop, then at 3 loops", [T[q][1][:3], T[q][3][:3]], [(0, 16384, 1), (1, 610, 0)])
print("\nAll numbers match.")
