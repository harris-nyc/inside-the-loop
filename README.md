# Inside the Loop

**What happens when the same model thinks longer about a single token?**

A looped model runs some of its layers several times before it writes each token. Thinking Machines released an open 26B model where you can change the number of loops. I kept the weights and the questions the same, changed only the loop count, and recorded about 226,000 one-token answers.

<p>
  <img src="visuals/blue/G-scales-with-loops.png" width="49%" alt="Answers that were right and 90%+ sure: 505, 790, 902, 958 and 955 at 1, 2, 3, 5 and 10 loops">
  <img src="visuals/blue/H-dynamic-looping.png" width="49%" alt="Simulated dynamic looping: average loops used rises from 1.5 on 1-step puzzles to 4.8 on 7-step puzzles">
</p>

## Results

**1. More loops, better answers, up to a limit.** 2,800 MMLU-Pro questions, one token each, no written reasoning.

| Loops | 1 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|
| Right | 43.7% | 50.1% | 53.0% | 53.9% | 53.9% |
| Right and 90%+ sure | 505 | 790 | 902 | 958 | 955 |

All 14 subjects improved from 1 to 3 loops. 363 answers were fixed and 103 broke. Confident mistakes also rose, from 108 to 162.

**2. Harder puzzles use more loops.** Lookup puzzles where each step depends on the last, clues in order, 300 per level.

| Loops | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 5-step puzzles right | 12% | 20% | 61% | 77% | 90% |

On 8-step puzzles, going from 5 to 10 loops took it from 59 to 122 right out of 300, even though the model never trained past 5. 52 of those 122 were wrong at every loop count from 1 to 5. With the clues shuffled, extra loops help much less.

**3. Too many loops can hurt.** 4-step lookup puzzles with the clues shuffled, 300 puzzles.

| Loops | 1 | 2 | 3 | 5 | 10 | 16 |
|---|---|---|---|---|---|---|
| Right | 22% | 28% | 79% | 84% | 74% | 71% |

From 5 to 16 loops it lost 41 answers it already had and gained 3. Of the 32 it lost between 5 and 10 loops, 17 went back to the same wrong answer it gave at 2 loops. The model was trained on 1 to 5 loops, so 10 and 16 are outside its training. On 200 one-step truth-teller puzzles (yes or no), it went from 200 right at 3 loops to 162 at 10. It depends on the task: 5-step puzzles with clues in order stay about flat, and 8-step ones keep improving.

**4. Simulated dynamic looping.** One rule: loop until the model is 90% sure, then stop (maximum 5). Nothing tells it how hard a puzzle is.

| Puzzle steps | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Average loops used | 1.5 | 1.8 | 2.1 | 2.9 | 4.1 | 4.5 | 4.8 | 4.6 |

Across these puzzles it scored 71.2% using 3.3 loops on average. Always using 4 loops scored 68.7%.

This is a replay of separate runs, not a model that decides live. On shuffled puzzles and MMLU-Pro, the rule did about as well as always using 3 loops, so it is not a general compute saving.

**5. Less rambling.** 400 STEM questions with thinking turned on.

| Loops | 1 | 3 | 5 |
|---|---|---|---|
| Right | 73.5% | 86.3% | 87.8% |
| Ran out of tokens | 81 | 27 | 21 |
| Tokens written | 1,898,826 | 1,129,273 | 1,026,091 |
| Times it wrote "Hmm" | 2,496 | 495 | 468 |

3 loops wrote 41% fewer tokens than 1 loop. Most of the gain comes from finishing before the 16,384-token limit: on the 313 questions both settings finished, scores were about equal. Each token takes about twice as long at 3 loops.

- **Computer science had the biggest drop.** On those 80 questions, 1 loop got 57 right with 350,396 tokens. 5 loops got 72 right with 140,245.
- **One question, two transcripts.** On `mmlupro-11727` (a convolution), 1 loop wrote the right answer 910 times, hit the token limit and never gave a final answer. 3 loops answered correctly in 610 tokens. Both are in `data/thinking_text.jsonl.gz`.

## Limits
- **This does not compare looped and non-looped models.** It is one looped model at different settings.
- **1 loop is not a normal model.** This one was mostly trained at 3 loops, so part of every 1 to 3 gain is a return to its usual setting. The gains from 3 to 5 and from 5 to 10 avoid that problem.
- **I only tested this one model.** Other looped models may behave differently.
- **More loops cost more.** One short answer took 30 / 38 / 47 / 67 ms at 1 / 2 / 3 / 5 loops. On the 400 STEM questions, 3 loops wrote 41% fewer tokens but used 28% more GPU energy than 1 loop.
- The shuffled puzzles were the main test chosen in advance (4 steps: 22% at 1 loop, 79% at 3). The in-order puzzles were a planned second version. The dynamic looping replay and the "90%+ sure" counts came later, from the same data.
- More limits, and every column explained: [data/README.md](data/README.md).

## Check it yourself
No GPU, no installs:

```bash
python3 code/check_numbers.py
```

It recomputes the main numbers above from the raw answers in `data/`.

## Rerun it
You need one H100 (80 GB) and Docker. The full run took under 4 hours and about $14.

```bash
mkdir -p ~/work && cp code/*.py data/pilot/*.gz ~/work/ && cp code/*.sh ~/ && chmod +x ~/*.sh
~/setup.sh                                  # model + pinned vLLM image
~/dl/bin/python ~/work/facts.py             # trivia questions
~/final.sh                                  # 21,455 questions at 9 loop counts
~/hard.sh                                   # MMLU-Pro and BIG-Bench Hard
~/think.sh                                  # the 400 thinking questions
```

I tidied these steps after the run and have not retested them on a fresh machine. If something breaks, please open an issue.

- Model: `thinkingmachines/TML-d24-varloop-research`, revision `bb6c158ff24e109820aeff6af9d5164f0f434398`
- Loop count is set with `hf_overrides={"text_config": {"loop_num_passes": N}}`
- `data/loop_count_check.json` shows the setting really changed how often each layer ran

## What's here
| Folder | Contents |
|---|---|
| `code/` | Question generators, runner, scoring, number check |
| `data/` | Every question, answer and probability |
| `visuals/` | Images and videos. `blue/` is drawn from `data/` by `src/`; `codex/` and `gemini/` were made with those tools |

To redraw the visuals: `cd visuals/src && npm install && pip install playwright && playwright install chromium`, then `THEME=blue python3 scale.py` (needs ffmpeg; `THEME=green` also works).

## Credits
- **[Thinking Machines](https://thinkingmachines.ai/news/inkling-2-mini/)** built and released the model. They also published a similar lookup test first, and the finding that recalling facts barely depends on loops.
- **[NVIDIA Dory 2.0](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-GGUF)** reports a similar pattern on a different looped model: gains that flatten as loops increase.
- Stopping early when a model is confident is an existing research idea, including for looped models ([1](https://arxiv.org/abs/2607.20519), [2](https://arxiv.org/abs/2609.15160)).
- Questions come from MMLU-Pro, MMLU, BIG-Bench Hard and PopQA, under their own licenses. The puzzles were generated for this project.

Code is MIT licensed.
