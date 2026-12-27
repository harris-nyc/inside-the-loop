"""What does a loop cost, and what does it save? Same questions with thinking ON at different loop counts.
Records output tokens, correctness, wall time and GPU energy. python think.py --passes 3"""
import argparse, collections, gzip, json, os, re, time
import run
D = run.D
ap = argparse.ArgumentParser()
ap.add_argument("--passes", type=int, required=True)
ap.add_argument("--effort", type=float, default=0.9)  # the model's default ("high")
a = ap.parse_args()

import pynvml
pynvml.nvmlInit()
g = pynvml.nvmlDeviceGetHandleByIndex(0)
J = lambda: pynvml.nvmlDeviceGetTotalEnergyConsumption(g) / 1000

Q = [json.loads(l) for l in open(f"{D}/hard.jsonl")]
by = collections.defaultdict(list)
for q in Q:
    by[q["task"]].append(q)
items = [q for t in ("mmlupro_math", "mmlupro_physics", "mmlupro_chemistry", "mmlupro_engineering", "mmlupro_computer_science") for q in by[t][:80]]
t = run.tok()
enc = lambda u: t.encode(f"<|message_system|><|content_text|>Thinking effort level: {a.effort}<|end_message|><|message_user|><|content_text|>{u}"
                         "<|end_message|><|message_model|>", add_special_tokens=False)
end = t.convert_tokens_to_ids("<|content_model_end_sampling|>")
from vllm import LLM, SamplingParams
llm = LLM(model=run.MODEL, hf_overrides={"text_config": {"loop_num_passes": a.passes}}, max_model_len=20480, max_logprobs=300,
          gpu_memory_utilization=0.9, enable_prefix_caching=False, seed=0, limit_mm_per_prompt={"image": 0}, max_num_seqs=128)
pr = [{"prompt_token_ids": enc(q["prompt"].replace("Reply with only one letter.", "Finish with a line 'Answer: X', where X is the letter."))} for q in items]
sp = SamplingParams(temperature=0, max_tokens=16384, stop_token_ids=[end], skip_special_tokens=False)
e0, t0 = J(), time.time()
outs = llm.generate(pr, sp)
e1, t1 = J(), time.time()
ok = tot = trunc = 0
with gzip.open(f"{D}/r_think_p{a.passes}.jsonl.gz", "wt") as f:
    for q, o in zip(items, outs):
        c = o.outputs[0]
        # no final-answer channel (cut off while thinking) means no answer; never score text from the thinking itself
        final = c.text.split("<|content_text|>")[-1] if "<|content_text|>" in c.text else ""
        m = re.findall(r"Answer:\s*\**\(?([A-J])\b", final)
        good = bool(m) and m[-1] == q["answer"]
        ok += good
        tot += len(c.token_ids)
        trunc += c.finish_reason == "length"
        f.write(json.dumps(dict(id=q["id"], task=q["task"], ok=good, ans=m[-1] if m else None, n_out=len(c.token_ids), finish=c.finish_reason, text=c.text)) + "\n")
# single-user decode speed
sp1 = SamplingParams(temperature=0, max_tokens=512, ignore_eos=True)
llm.generate(pr[:1], sp1, use_tqdm=False)
x = time.time(); llm.generate(pr[:1], sp1, use_tqdm=False); solo = 512 / (time.time() - x)
# one-token answers: energy per 1,000
oi = [json.loads(l) for l in gzip.open(f"{D}/q_final.jsonl.gz", "rt")]
oi = [{"prompt_token_ids": i["ids"]} for i in oi if i["task"] == "heist"][:3000]
e2, t2 = J(), time.time()
llm.generate(oi, SamplingParams(temperature=0, max_tokens=1))
e3, t3 = J(), time.time()
r = dict(passes=a.passes, effort=a.effort, n=len(items), correct=ok, out_tokens=tot, truncated=trunc, wall_s=round(t1 - t0, 1), energy_kj=round((e1 - e0) / 1000, 1),
         solo_tok_s=round(solo, 1), one_token_n=len(oi), one_token_s=round(t3 - t2, 1), one_token_kj=round((e3 - e2) / 1000, 2))
print("THINK", json.dumps(r))
json.dump(r, open(f"{D}/think_p{a.passes}.json", "w"))
