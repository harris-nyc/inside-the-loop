"""python analyze.py --split pilot  ->  accuracy tables, reliable depth with CIs, flips, where the probability sits."""
import argparse, collections, glob, gzip, json, os, re
import numpy as np

D = os.environ.get("IOT_DIR", "/work")


def load(split):
    Q = {}
    for l in gzip.open(f"{D}/q_{split}.jsonl.gz", "rt"):
        i = json.loads(l)
        i.pop("ids"), i.pop("cand_ids")
        Q[i["id"]] = i
    R = {}
    for f in glob.glob(f"{D}/r_{split}_p*.jsonl.gz"):
        R[int(re.search(r"_p(\d+)\.", f)[1])] = {r["id"]: r for r in map(json.loads, gzip.open(f, "rt"))}
    for p in R:
        for i, r in R[p].items():  # forced choice: the most likely valid answer
            r["fok"] = max(r["p"], key=r["p"].get) == Q[i]["answer"] and max(r["p"].values()) > 0
        assert set(R[p]) == set(Q), f"pass {p} is missing questions"
    return Q, dict(sorted(R.items()))


def depth(ks, acc, th=.8):
    """Longest chain solved at >= th, requiring every shorter level to pass too; linear between levels. 0 if k=1 fails."""
    if acc[0] < th:
        return 0.0
    for (k0, a0), (k1, a1) in zip(zip(ks, acc), zip(ks[1:], acc[1:])):
        if a1 < th:
            return k0 + (k1 - k0) * (a0 - th) / (a0 - a1)
    return float(ks[-1])


def OK(r):  # forced choice among valid answers
    return r["fok"]


def main(split, boot=2000):
    Q, R = load(split)
    P = list(R)
    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    for q in Q.values():
        groups[q["task"], q["fmt"]][q["k"]].append(q["id"])
    rng = np.random.default_rng(0)
    out = dict(split=split, passes=P, n_questions=len(Q), n_answers=len(Q) * len(P), tasks={})
    for (t, fm), byk in sorted(groups.items()):
        ks = sorted(byk)
        M = {p: [np.array([OK(R[p][i]) for i in byk[k]], float) for k in ks] for p in P}
        idx = [[rng.integers(0, len(byk[k]), len(byk[k])) for _ in range(boot)] for k in ks]  # same resample for every pass
        rec = dict(ks=ks, n=[len(byk[k]) for k in ks], chance=1 / len(Q[byk[ks[0]][0]]["candidates"]), acc={}, depth={}, inlabel={}, pcorrect={})
        B = {}
        for p in P:
            rec["acc"][p] = [round(float(m.mean()), 4) for m in M[p]]
            rec["inlabel"][p] = round(float(np.mean([R[p][i]["out"].strip() in Q[i]["candidates"] for k in ks for i in byk[k]])), 4)
            rec["pcorrect"][p] = [round(float(np.mean([R[p][i]["p"][Q[i]["answer"]] for i in byk[k]])), 4) for k in ks]
            b = np.array([[M[p][j][idx[j][s]].mean() for j in range(len(ks))] for s in range(boot)])
            B[p] = np.array([depth(ks, r) for r in b])
            rec["depth"][p] = [round(depth(ks, rec["acc"][p]), 2), *np.round(np.percentile(B[p], [2.5, 97.5]), 2).tolist()]
        fl = {}
        ids = [i for k in ks for i in byk[k]]
        for a, b in zip(P, P[1:]):
            x, y = [np.array([OK(R[p][i]) for i in ids]) for p in (a, b)]
            fl[f"{a}->{b}"] = [int((~x & y).sum()), int((x & ~y).sum())]
        rec["flips_fixed_broken"] = fl
        if t in ("satellite", "org", "pydict") and fm != "mc":  # average probability on each step of the true chain
            rec["mass"] = {p: {k: [round(float(np.mean([R[p][i]["p"].get(Q[i]["meta"]["path"][j], 0) for i in byk[k]])), 4)
                                   for j in range(k + 1)] for k in ks} for p in P}
        out["tasks"][f"{t}/{fm}"] = rec
        print(f"\n== {t}/{fm}  (guessing {rec['chance']:.0%}, n={rec['n'][0]}/level)")
        print("pass  " + " ".join(f"k={k:<4}" for k in ks) + "  depth@80% [95% CI]   valid")
        for p in P:
            d = rec["depth"][p]
            print(f"{p:>4}  " + " ".join(f"{a:6.0%}" for a in rec["acc"][p]) + f"  {d[0]:.1f} [{d[1]:.1f}, {d[2]:.1f}]   {rec['inlabel'][p]:.0%}")
    json.dump(out, open(f"{D}/summary_{split}.json", "w"))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--split", default="pilot")
    main(a.parse_args().split)
