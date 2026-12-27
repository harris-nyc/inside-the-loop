"""One-token runner. One process = one loop count.

  python run.py prep  --split pilot --plan pilot     # build questions + token ids
  python run.py eval  --split pilot --passes 3       # answer them all, one token each
  python run.py verify --passes 3                    # count real layer calls per forward
"""
import argparse, gzip, json, os, time, collections

MODEL = os.environ.get("MODEL", "thinkingmachines/TML-d24-varloop-research")
D = os.environ.get("IOT_DIR", "/work")
PREFILL = "Answer:"

K = [1, 2, 3, 4, 5, 6, 8]
K8 = [1, 2, 3, 4, 5, 6, 7, 8]
KS = [1, 2, 3, 4, 6, 8, 12, 16]
PLANS = {
    "pilot": [("satellite", "direct", K, 40), ("satellite", "both", K, 40), ("satellite", "mc", K, 40),
              ("heist", "direct", K, 40), ("heist", "both", K, 40), ("org", "direct", K, 40), ("org", "both", K, 40),
              ("cups", "direct", [1, 2, 3, 4, 6, 8, 12], 40), ("pydict", "direct", K, 40), ("pycalls", "direct", K, 40),
              ("liars", "direct", K, 40), ("turns", "direct", KS, 40), ("arith", "direct", KS, 40),
              ("factchain", "mc", [1, 2], 120)],
    # Frozen after the pilots, before any final question was run. Main task: heist/both.
    "final": [("heist", "both", K8, 300), ("heist", "ordered", K8, 300), ("heist", "reversed", K8, 200),
              ("relay", "both", K8, 200), ("pynest", "both", K8, 300), ("pycalls", "both", K, 200), ("pydict", "both", [1, 2, 3, 4], 200),
              ("satellite", "both", [1, 2, 3, 4, 5], 200), ("org", "both", [1, 2, 3, 4, 5], 200), ("cups", "names", [1, 2, 3, 4, 6, 8], 100),
              ("liars", "direct", [1, 2, 3, 4], 200), ("arith", "direct", [1, 2, 3, 4, 5, 6, 8, 10], 300),
              ("factchain", "mc", [1, 2], 240), ("memchain", "mc", [1, 2, 3], 160)],
    "pilot2": [("relay", "both", K, 40), ("heist", "ordered", K, 40), ("heist", "reversed", K, 40), ("heist", "mc", K, 40),
               ("cups", "colors", K, 40), ("cups", "names", K, 40), ("pynest", "both", K, 40), ("pynest", "direct", K, 40),
               ("pydict", "both", K, 40), ("pycalls", "both", K, 40), ("memchain", "mc", [1, 2, 3], 120)],
}


def tok():
    from transformers import AutoTokenizer
    return AutoTokenizer.from_pretrained(MODEL)


def encode(t, user, prefill=PREFILL):
    """Thinking effort 0, then open the model's reply in its *answer* channel (never the thinking
    channel) with 'Answer:' already written. The next token is the answer and the only one generated."""
    s = ("<|message_system|><|content_text|>Thinking effort level: 0<|end_message|>"
         "<|message_user|><|content_text|>" + user + "<|end_message|>"
         "<|message_model|><|content_text|>" + prefill)
    return t.encode(s, add_special_tokens=False)


def facts(n_per=120):
    """MMLU trivia-style subjects, written to facts.jsonl by facts.py on the host."""
    by = collections.defaultdict(list)
    for l in open(f"{D}/facts.jsonl"):
        i = json.loads(l)
        by[i["meta"]["subject"]].append(i)
    return [i for v in by.values() for i in v[:n_per]]


def prep(a):
    import tasks
    t = tok()
    one = lambda w: len(t.encode(" " + w, add_special_tokens=False)) == 1
    V = tasks.filter_vocab(one)
    print("vocab", {k: (len(v) if k != "HEIST" else [(n, len(p)) for n, p in v]) for k, v in V.items()})
    assert min(len(p) for _, p in V["HEIST"]) >= 8 and min(len(V[k]) for k in ("STARS", "PEOPLE", "SERVICES")) >= 20
    plan = PLANS.get(a.plan, []) if a.split == "hard" else PLANS.get(a.plan) or json.load(open(a.plan))
    extra = [json.loads(l) for l in open(f"{D}/popqa.jsonl")] if os.path.exists(f"{D}/popqa.jsonl") else []
    # final questions may not repeat any pilot question (factchain/memchain are fixed sets of real facts)
    avoid = set()
    if a.split == "final":
        for s in ("pilot", "pilot2"):
            avoid |= {i["prompt"] for i in map(json.loads, gzip.open(f"{D}/q_{s}.jsonl.gz", "rt"))
                      if i["task"] not in ("factchain", "memchain")}
    items = tasks.make(a.split, [tuple(p) for p in plan], V, avoid)
    if a.split == "hard":
        items = [json.loads(l) for l in open(f"{D}/hard.jsonl")]
    elif a.split != "pilot2":
        items += facts(40 if a.split == "pilot" else 400)
    if a.split == "pilot2":
        items += extra[:200]
    elif a.split == "final":
        items += extra[200:]
    bad = 0
    for it in items:
        digit = it["task"] == "arith"  # " 7" is two tokens (space, digit), so the space goes in the prefill
        it["ids"] = encode(t, it["prompt"], PREFILL + " " if digit else PREFILL)
        # each candidate may be written with or without the leading space; both must be one token
        c = {}
        for w in it["candidates"]:
            v = [t.encode(x, add_special_tokens=False) for x in (" " + w, w)]
            c[w] = [x[0] for x in v if len(x) == 1]
            bad += len(v[1] if digit else v[0]) != 1
        it["cand_ids"] = c
    if a.split == "hard":
        drop = {i["task"] for i in items if any(not v for v in i["cand_ids"].values()) or
                any(len(t.encode(" " + w, add_special_tokens=False)) != 1 for w in i["candidates"])}
        items, bad = [i for i in items if i["task"] not in drop], 0
        print("dropped (answers are not single tokens):", drop)
    # the label must stay its own token when it follows the prefill
    chk = t.encode(PREFILL + " A", add_special_tokens=False)
    assert chk == t.encode(PREFILL, add_special_tokens=False) + t.encode(" A", add_special_tokens=False), chk
    assert bad == 0, f"{bad} multi-token labels"
    with gzip.open(f"{D}/q_{a.split}.jsonl.gz", "wt") as f:
        for it in items:
            f.write(json.dumps(it) + "\n")
    print(len(items), "questions; mean prompt tokens", sum(len(i["ids"]) for i in items) / len(items))
    print("EXAMPLE:", repr(t.decode(items[0]["ids"])))


def engine(p, **kw):
    from vllm import LLM
    return LLM(model=MODEL, hf_overrides={"text_config": {"loop_num_passes": p}}, max_model_len=4096,
               max_logprobs=300, gpu_memory_utilization=0.9, enable_prefix_caching=False, seed=0,
               limit_mm_per_prompt={"image": 0}, **kw)


def evaluate(a):
    from vllm import SamplingParams
    import vllm
    items = [json.loads(l) for l in gzip.open(f"{D}/q_{a.split}.jsonl.gz", "rt")]
    t0 = time.time()
    llm = engine(a.passes)
    t1 = time.time()
    sp = SamplingParams(temperature=0, max_tokens=1, logprobs=200, detokenize=True)
    outs = llm.generate([{"prompt_token_ids": i["ids"]} for i in items], sp)
    t2 = time.time()
    acc = collections.defaultdict(lambda: [0, 0])
    with gzip.open(f"{D}/r_{a.split}_p{a.passes}.jsonl.gz", "wt") as f:
        for it, o in zip(items, outs):
            c = o.outputs[0]
            assert len(c.token_ids) == 1
            lp = {int(k): v.logprob for k, v in c.logprobs[0].items()}
            import math
            pr = {w: sum(math.exp(lp[i]) for i in set(ids) if i in lp) for w, ids in it["cand_ids"].items()}
            top = c.text.strip()
            ok = top == it["answer"]
            forced = max(pr, key=pr.get)  # most likely *valid* answer = what constrained decoding would output
            fok = forced == it["answer"] and pr[forced] > 0
            f.write(json.dumps(dict(id=it["id"], out=c.text, tok=c.token_ids[0], n_out=1, ok=ok, forced=forced, fok=fok,
                                    p={w: round(x, 6) for w, x in pr.items()})) + "\n")
            s = acc[(it["task"], it["fmt"], it["k"])]
            s[0] += fok
            s[1] += 1
    # latency: one request at a time, one output token
    lat = []
    one = next((i for i in items if i["task"] == "heist"), items[0])
    for j in range(25):
        x = time.perf_counter()
        llm.generate([{"prompt_token_ids": one["ids"]}], sp, use_tqdm=False)
        lat.append(time.perf_counter() - x)
    lat = sorted(lat[5:])
    info = dict(passes=a.passes, split=a.split, n=len(items), load_s=t1 - t0, eval_s=t2 - t1, latency_ms_median=1000 * lat[len(lat) // 2],
                latency_prompt_tokens=len(one["ids"]), vllm=vllm.__version__, model=MODEL)
    json.dump(info, open(f"{D}/info_{a.split}_p{a.passes}.json", "w"))
    print(info)
    rows = collections.defaultdict(dict)
    for (t, fm, k), (c, n) in acc.items():
        rows[(t, fm)][k] = f"{100 * c / n:.0f}"
    for r in sorted(rows):
        print(f"p{a.passes}", *r, " ".join(f"k{k}:{v}" for k, v in sorted(rows[r].items())))


def _count(model):
    import torch
    cnt = {}
    for name, m in model.named_modules():
        # vLLM's loop executor calls each layer's expert block once per visit, so that is what we count
        s = name.split(".")
        if s[-1] == "mlp" and len(s) > 2 and s[-3] == "layers" and "visual" not in name:
            cnt[name] = 0

            def h(mod, i, o, n=name):
                cnt[n] += 1
            m.register_forward_hook(h)
    model._iot = cnt
    return sorted(cnt)


def verify(a):
    os.environ["VLLM_ENABLE_V1_MULTIPROCESSING"] = "0"
    from vllm import SamplingParams
    llm = engine(a.passes, enforce_eager=True)
    llm.apply_model(_count)
    llm.apply_model(lambda m: [m._iot.__setitem__(k, 0) for k in m._iot] and None)
    t = tok()
    o = llm.generate([{"prompt_token_ids": encode(t, "What is the capital of France? Reply with only the answer.")}],
                     SamplingParams(temperature=0, max_tokens=1, logprobs=5))
    c = llm.apply_model(lambda m: dict(m._iot))[0]
    c = {int(k.split(".")[-2]): v for k, v in c.items()}
    r = dict(passes=a.passes, calls_per_layer=[c[i] for i in sorted(c)], total=sum(c.values()), expected=12 + 12 * a.passes, out=o[0].outputs[0].text,
             n_out=len(o[0].outputs[0].token_ids))
    print("VERIFY", json.dumps(r))
    json.dump(r, open(f"{D}/verify_p{a.passes}.json", "w"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--split", default="pilot")
    ap.add_argument("--plan", default="pilot")
    ap.add_argument("--passes", type=int, default=3)
    a = ap.parse_args()
    dict(prep=prep, eval=evaluate, verify=verify)[a.cmd](a)
