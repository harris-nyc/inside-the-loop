"""Factual-recall control: six MMLU subjects that mostly test stored knowledge (cais/mmlu, test split)."""
import json, os, random
from datasets import load_dataset
SUBS = ["miscellaneous", "global_facts", "high_school_geography", "prehistory", "world_religions", "astronomy"]
with open(os.path.expanduser("~/work/facts.jsonl"), "w") as f:
    for s in SUBS:
        ds = load_dataset("cais/mmlu", s, split="test")
        ix = list(range(len(ds)))
        random.Random("facts|" + s).shuffle(ix)
        for i in ix[:400]:
            r = ds[i]
            p = r["question"] + "\n" + "\n".join(f"{l}. {c}" for l, c in zip("ABCD", r["choices"])) + "\n\nReply with only one letter."
            f.write(json.dumps(dict(id=f"facts-{s}-{i}", task="facts", fmt="mc", k=1, prompt=p, candidates=list("ABCD"),
                                    answer="ABCD"[r["answer"]], meta=dict(subject=s))) + "\n")

# Long-tail recall: PopQA (akariasai/PopQA, test) turned into 5-option questions. Wrong options are real answers
# to other questions of the same type, and never an accepted answer to this one.
rng = random.Random("popqa")
ds = [r for r in load_dataset("akariasai/PopQA", split="test") if r["prop"] in
      ("author", "director", "composer", "producer", "screenwriter", "place of birth", "country", "capital", "sport", "occupation", "genre", "father", "mother")]
pool = {}
for r in ds:
    pool.setdefault(r["prop"], set()).add(r["obj"])
rng.shuffle(ds)
n, seen = 0, set()
with open(os.path.expanduser("~/work/popqa.jsonl"), "w") as f:
    for r in ds:
        good = {x.lower() for x in json.loads(r["possible_answers"])} | {r["obj"].lower()}
        w = [o for o in sorted(pool[r["prop"]]) if o.lower() not in good]
        if len(w) < 4 or r["question"] in seen:
            continue
        seen.add(r["question"])
        o = rng.sample(w, 4)
        pos = n % 5
        o = o[:pos] + [r["obj"]] + o[pos:]
        p = r["question"] + "\n" + "\n".join(f"{l}. {c}" for l, c in zip("ABCDE", o)) + "\n\nReply with only one letter."
        f.write(json.dumps(dict(id=f"popqa-{r['id']}", task="popqa", fmt="mc", k=1, prompt=p, candidates=list("ABCDE"), answer="ABCDE"[pos],
                                meta=dict(prop=r["prop"], pop=r["s_pop"], options=o))) + "\n")
        n += 1
        if n == 1200:
            break
