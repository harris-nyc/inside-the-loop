"""Standard hard benchmarks in the same one-token format: MMLU-Pro (TIGER-Lab/MMLU-Pro) and BIG-Bench Hard (lukaemon/bbh)."""
import json, os, random, re
from datasets import load_dataset
out = []
ds = load_dataset("TIGER-Lab/MMLU-Pro", split="test")
by = {}
for r in ds:
    by.setdefault(r["category"], []).append(r)
for c, v in sorted(by.items()):
    random.Random("mmlupro|" + c).shuffle(v)
    for r in v[:200]:
        L = "ABCDEFGHIJ"[:len(r["options"])]
        p = r["question"] + "\n" + "\n".join(f"{l}. {o}" for l, o in zip(L, r["options"])) + "\n\nReply with only one letter."
        if len(p) < 9000:
            out.append(dict(id=f"mmlupro-{r['question_id']}", task="mmlupro_" + c.replace(" ", "_"), fmt="mc", k=1, prompt=p,
                            candidates=list(L), answer=r["answer"], meta={}))
for t in """logical_deduction_three_objects logical_deduction_five_objects logical_deduction_seven_objects tracking_shuffled_objects_three_objects
tracking_shuffled_objects_five_objects tracking_shuffled_objects_seven_objects temporal_sequences date_understanding navigate web_of_lies
boolean_expressions formal_fallacies reasoning_about_colored_objects penguins_in_a_table causal_judgement disambiguation_qa""".split():
    try:
        ds = load_dataset("lukaemon/bbh", t, split="test")
    except Exception as e:
        print("skip", t, str(e)[:100]); continue
    rows = list(ds)
    if re.fullmatch(r"\([A-Z]\)", rows[0]["target"].strip()):
        for i, r in enumerate(rows):
            L = re.findall(r"^\(([A-Z])\)", r["input"], re.M)
            a = r["target"].strip("() ")
            if a in L and len(set(L)) == len(L):
                out.append(dict(id=f"bbh-{t}-{i}", task="bbh_" + t, fmt="mc", k=1, prompt=r["input"] + "\n\nReply with only one letter.",
                                candidates=L, answer=a, meta={}))
    else:
        C = sorted({r["target"].strip() for r in rows})
        for i, r in enumerate(rows):
            out.append(dict(id=f"bbh-{t}-{i}", task="bbh_" + t, fmt="word", k=1,
                            prompt=r["input"] + "\n\nReply with only one word: " + " or ".join(C) + ".", candidates=C, answer=r["target"].strip(), meta={}))
with open(os.path.expanduser("~/work/hard.jsonl"), "w") as f:
    for o in out:
        f.write(json.dumps(o) + "\n")
import collections
print(len(out), collections.Counter(o["task"] for o in out))
