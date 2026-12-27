# Inside the Loop

**Testing the effect of looping on intelligence density: how much smarter does a single token get when the same model loops more?**

A looped model runs some of its layers several times before it writes each token. Thinking Machines released an open 26B model where the number of loops can be changed. I kept the weights and the questions the same, changed only the loop count from 1 to 16, and recorded about 226,000 one-token answers to 28,088 questions. I also ran 400 STEM questions with thinking turned on.

<p>
  <img src="visuals/codex/media/10-one-token-footer.png" width="32%" alt="300 five-step puzzles, one token per answer: 12% right at 1 loop, 90% at 5 loops">
  <img src="visuals/blue/J-harder-puzzle-more-loops.png" width="32%" alt="Average loops used by the stop-when-sure rule: 1.5 on 1-step puzzles up to 4.8 on 7-step puzzles">
  <img src="visuals/codex/media/11-less-writing-footer.png" width="32%" alt="400 STEM questions: 294 right with 1.9M tokens at 1 loop, 345 right with 1.1M tokens at 3 loops">
</p>

## Main findings
1. **More loops, better answers, up to a limit.** On 2,800 MMLU-Pro questions, one-token accuracy went from 43.7% at 1 loop to 53.0% at 3 and 53.9% at 5, then stopped. Answers that were right and 90%+ sure went from 505 to 902 to 958.
2. **Harder puzzles need more loops.** Five-step puzzles with clues in order went from 12% at 1 loop to 90% at 5. Eight-step puzzles kept improving to 10 loops, twice the most the model was trained on.
3. **Too many loops can hurt.** On four-step puzzles with shuffled clues, accuracy peaked at 84% with 5 loops and fell to 71% at 16.
4. **Stopping when sure puts loops where they are needed.** On puzzles with clues in order, a simulated rule used 1.5 loops on the easiest and nearly 5 on the hardest. It beat a fixed 4 loops while using 18% fewer. On other question sets it did about as well as a fixed 3 loops.
5. **With thinking on, 3 loops wrote 41% fewer tokens and got 51 more of 400 right.** It still used 28% more GPU energy.
6. **Recalling facts depends much less on loops.** From 1 to 3 loops, obscure trivia went from 41% to 45% and MMLU trivia from 75% to 82%. Both were flat after that.

**Contents:** [Setup](#setup) · [Results](#results) · [Limits](#limits) · [Check it yourself](#check-it-yourself) · [Rerun it](#rerun-it) · [What's here](#whats-here) · [Credits](#credits)

---

# Setup

### The model
[`thinkingmachines/TML-d24-varloop-research`](https://huggingface.co/thinkingmachines/TML-d24-varloop-research), revision `bb6c158ff24e109820aeff6af9d5164f0f434398`. It is a 26.4B-parameter mixture-of-experts model with 24 layers. The first 6 and last 6 layers run once. The middle 12 run as many times as you ask.

Thinking Machines trained it on 1 to 5 loops, mostly 3, and did reinforcement learning at 3 loops only. So 6, 8, 10 and 16 loops are outside its training.

### Changing the loop count
The only setting that changes between runs is `hf_overrides={"text_config": {"loop_num_passes": N}}` in vLLM. Each loop count is its own run with its own engine.

To confirm the setting works, I counted how often each layer ran. At 1, 3, 5 and 10 loops the total was 24, 48, 72 and 132 layer calls, exactly as expected ([`data/loop_count_check.json`](data/loop_count_check.json)).

### Hardware and software
One Nvidia H100 PCIe (80 GB) on Lambda, vLLM 0.36.0rc1.dev845, original checkpoint with no extra quantization. All runs were on December 25, 2026. The full set took under 4 hours and about $14.

### One token per answer
To measure what looping does inside a token, the model gets no room to reason in writing:
- Thinking effort is set to 0.
- The reply is opened for it with `Answer:` already written.
- It produces exactly **one** token, and that token is the answer.
- Decoding is greedy, so there is no randomness from sampling.

**Scoring.** The answer is the most likely *valid* option (forced choice). The unconstrained token is saved too. On MMLU-Pro both give nearly the same score.

**"90%+ sure"** means the chosen option holds at least 90% of the probability the model gave to all valid options.

### Questions
| Set | Questions | Loop counts |
|---|---|---|
| Puzzles, code, arithmetic and fact chains, generated for this project | 19,110 | 1, 2, 3, 4, 5, 6, 8, 10, 16 |
| Trivia: 1,345 from six MMLU subjects, 1,000 from PopQA | 2,345 | 1, 2, 3, 4, 5, 6, 8, 10, 16 |
| MMLU-Pro: 200 random questions from each of 14 subjects | 2,800 | 1, 2, 3, 5, 10 |
| BIG-Bench Hard: 16 tasks | 3,833 | 1, 2, 3, 5, 10 |
| MMLU-Pro STEM with thinking on: 80 each from 5 subjects | 400 | 1, 3, 5 |

**The lookup puzzles** are the main test. Every puzzle has 8 small tables, and only the first few are needed. A five-step example:

> Start with the suspect Emma and follow the case file to the city, then color, then animal, then food, then object. What is the object?
>
> suspect to city: Mark = Paris, **Emma = Sydney**, Leo = Boston, ...<br>
> city to color: Paris = yellow, **Sydney = black**, ...<br>
> color to animal: red = bird, **black = dog**, ...<br>
> animal to food: sheep = tomato, **dog = cake**, ...<br>
> food to object: milk = phone, **cake = radio**, ...<br>
> (3 more tables that are not needed)

The answer is *radio*. Each step depends on the one before it, so the model has to do five lookups inside one token. Guessing gets 12%. The tables come in three orders: **in order** (as above), **shuffled**, and **reversed**.

### What was decided before the run
Task formats and difficulty were picked on separate pilot questions, using accuracy at 3 loops. The final questions are new and do not repeat the pilot puzzles (a few trivia questions overlap, see the [data guide](data/README.md)). The shuffled lookup puzzles were chosen as the main test in advance. The in-order and reversed versions were planned second versions.

The dynamic looping replay, the "90%+ sure" counts and the word counts came later, from the same data.

### Checks
- Every generated answer was re-derived from the prompt text by separate code ([`code/test_tasks.py`](code/test_tasks.py)).
- All 6,633 benchmark questions were run a second time at 1 and 3 loops in a different order. **100% of the answers were identical.**
- Two independent AI reviews rescored the data. They found two small scoring errors, both fixed and listed in the [data guide](data/README.md#corrections-and-notes).

---

# Results
Every table below is printed from the raw answers by [`code/tables.py`](code/tables.py). Unless noted, numbers are % right.

## 1. MMLU-Pro: better answers up to about 5 loops
2,800 hard multiple-choice questions, one token each.

| Loops | 1 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|
| Right (of 2,800) | 1,223 | 1,402 | 1,483 | 1,509 | 1,508 |
| Right, % | 43.7 | 50.1 | 53.0 | 53.9 | 53.9 |
| Right and 90%+ sure | 505 | 790 | 902 | 958 | 955 |
| Wrong and 90%+ sure | 108 | 150 | 162 | 149 | 155 |

- From 1 to 3 loops, 363 answers were fixed and 103 broke.
- From 5 to 10 loops nothing changed overall.
- About 88% of the 1 to 5 gain in "right and sure" answers had arrived by loop 3.
- Confidence is not free: answers that were *wrong* and 90%+ sure also rose, from 108 to 162.

All 14 subjects improved from 1 to 3 loops:

| Subject, % right (200 each) | 1 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|
| Biology | 80.5 | 84.0 | 87.0 | 87.5 | 88.0 |
| Business | 24.5 | 27.0 | 29.5 | 32.5 | 31.0 |
| Chemistry | 23.0 | 27.0 | 28.0 | 29.5 | 29.5 |
| Computer science | 47.5 | 53.5 | 59.5 | 58.5 | 59.0 |
| Economics | 62.0 | 68.0 | 70.0 | 70.5 | 71.5 |
| Engineering | 23.5 | 34.0 | 37.5 | 36.0 | 36.5 |
| Health | 57.0 | 63.5 | 68.0 | 70.5 | 69.0 |
| History | 41.5 | 53.5 | 57.0 | 56.5 | 56.5 |
| Law | 45.0 | 49.5 | 49.5 | 48.5 | 52.0 |
| Math | 26.5 | 29.0 | 32.0 | 35.0 | 36.5 |
| Other | 44.0 | 54.0 | 56.5 | 58.5 | 57.5 |
| Philosophy | 47.5 | 53.5 | 60.0 | 61.0 | 60.5 |
| Physics | 22.5 | 30.0 | 31.0 | 33.5 | 32.5 |
| Psychology | 66.5 | 74.5 | 76.0 | 76.5 | 74.0 |

## 2. BIG-Bench Hard: big gains on logic, none on tracking
| Task, % right | Questions | 1 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|---|
| Boolean expressions | 250 | 57.6 | 59.2 | 68.0 | 66.0 | 69.2 |
| Causal judgement | 187 | 58.3 | 59.9 | 62.6 | 63.1 | 61.0 |
| Date understanding | 250 | 57.6 | 64.8 | 71.6 | 73.6 | 73.6 |
| Disambiguation QA | 250 | 42.0 | 57.6 | 62.4 | 60.4 | 58.8 |
| Formal fallacies | 250 | 54.8 | 48.8 | 65.6 | 68.4 | 65.6 |
| Logical deduction five objects | 250 | 45.2 | 55.2 | 58.4 | 58.0 | 57.6 |
| Logical deduction seven objects | 250 | 39.6 | 54.0 | 59.2 | 58.4 | 59.6 |
| Logical deduction three objects | 250 | 49.6 | 77.6 | 84.0 | 82.4 | 80.0 |
| Navigate | 250 | 67.6 | 62.8 | 71.6 | 71.6 | 72.8 |
| Penguins in a table | 146 | 45.2 | 66.4 | 73.3 | 70.5 | 74.0 |
| Reasoning about colored objects | 250 | 64.8 | 78.8 | 84.4 | 81.2 | 81.2 |
| Temporal sequences | 250 | 94.0 | 99.6 | 99.6 | 99.6 | 100.0 |
| Tracking shuffled objects five objects | 250 | 18.0 | 19.6 | 16.0 | 15.6 | 15.6 |
| Tracking shuffled objects seven objects | 250 | 13.6 | 12.8 | 12.8 | 13.2 | 10.8 |
| Tracking shuffled objects three objects | 250 | 30.8 | 30.4 | 28.8 | 29.2 | 31.2 |
| Web of lies | 250 | 49.2 | 52.8 | 49.2 | 48.8 | 48.8 |
| **Average of the 16 tasks** | 3833 | **49.2** | **56.3** | **60.5** | **60.0** | **60.0** |

Three-object logic went from 50% to 84%. The shuffled-object and web-of-lies tasks stayed near guessing at every loop count. The model often gives a default answer on those, so I would not read them as proof that loops cannot help with tracking.

## 3. Lookup puzzles: more steps need more loops
**Clues in order.** 300 puzzles per row.

| Steps | 1 loop | 2 loops | 3 loops | 4 loops | 5 loops | 6 loops | 8 loops | 10 loops | 16 loops |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| 2 | 95 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| 3 | 72 | 93 | 99 | 100 | 100 | 100 | 100 | 100 | 100 |
| 4 | 16 | 47 | 97 | 100 | 99 | 100 | 99 | 98 | 99 |
| 5 | 12 | 20 | 61 | 77 | 90 | 89 | 88 | 87 | 89 |
| 6 | 13 | 14 | 27 | 37 | 51 | 57 | 63 | 65 | 67 |
| 7 | 15 | 13 | 14 | 21 | 31 | 34 | 41 | 42 | 43 |
| 8 | 11 | 12 | 14 | 15 | 20 | 25 | 38 | 41 | 42 |

One and two steps are solved almost at once. Three needs about 3 loops, five needs about 5, and six to eight keep improving past 5.

**Clues shuffled.** 300 puzzles per row.

| Steps | 1 loop | 2 loops | 3 loops | 4 loops | 5 loops | 6 loops | 8 loops | 10 loops | 16 loops |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| 2 | 100 | 98 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| 3 | 60 | 78 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| 4 | 22 | 28 | 79 | 83 | 84 | 79 | 75 | 74 | 71 |
| 5 | 13 | 14 | 32 | 32 | 33 | 29 | 26 | 27 | 25 |
| 6 | 14 | 16 | 16 | 14 | 16 | 16 | 15 | 15 | 16 |
| 7 | 12 | 15 | 14 | 11 | 12 | 12 | 13 | 14 | 15 |
| 8 | 11 | 11 | 12 | 11 | 12 | 12 | 12 | 12 | 13 |

Order matters a lot. With 5 loops the model solves 90% of five-step puzzles when the clues are in order and 33% when they are shuffled. Extra loops barely help past four steps here.

<details><summary>Clues in reverse order (200 puzzles per row)</summary>

| Steps | 1 loop | 2 loops | 3 loops | 4 loops | 5 loops | 6 loops | 8 loops | 10 loops | 16 loops |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| 2 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| 3 | 40 | 82 | 100 | 99 | 100 | 100 | 100 | 100 | 100 |
| 4 | 14 | 35 | 86 | 85 | 83 | 79 | 75 | 74 | 70 |
| 5 | 17 | 18 | 36 | 35 | 37 | 36 | 32 | 35 | 34 |
| 6 | 9 | 9 | 15 | 19 | 19 | 15 | 15 | 16 | 13 |
| 7 | 9 | 15 | 12 | 17 | 17 | 16 | 18 | 20 | 17 |
| 8 | 11 | 11 | 14 | 12 | 14 | 14 | 15 | 14 | 15 |

</details>

### Going past its training
The model never trained past 5 loops. On long in-order puzzles, 10 loops still helped:

| 5 to 10 loops | Steps | Right at 5 | Right at 10 | Gained | Lost |
|---|---|---|---|---|---|
| In order | 4 | 298 | 294 | 1 | 5 |
| In order | 5 | 269 | 262 | 8 | 15 |
| In order | 6 | 154 | 195 | 49 | 8 |
| In order | 7 | 92 | 127 | 52 | 17 |
| In order | 8 | 59 | 122 | 75 | 12 |
| Shuffled | 4 | 251 | 221 | 2 | 32 |
| Shuffled | 5 | 99 | 82 | 11 | 28 |
| Shuffled | 6 | 48 | 46 | 12 | 14 |
| Shuffled | 7 | 37 | 41 | 11 | 7 |
| Shuffled | 8 | 37 | 37 | 9 | 9 |

On eight-step puzzles it went from 59 to 122 right. **52 of those 122 were wrong at every loop count from 1 to 5.**

### One puzzle, changing its mind
The Emma puzzle above, showing how the probability moves between the wrong answer and the right one:

| Loops | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| lamp | 98% | 94% | 72% | 14% | 3% |
| radio | 0% | 0% | 1% | 74% | 97% |

At 1 loop the model is 98% sure of the wrong answer. By 5 loops it is 97% sure of the right one.

## 4. Too many loops can hurt
<img src="visuals/blue/I-overthinking.png" width="380" alt="Four-step shuffled puzzles: 71% right at 16 loops, down from 84% at 5">

- **Four-step shuffled puzzles:** 22 / 28 / 79 / 84 / 74 / 71% at 1 / 2 / 3 / 5 / 10 / 16 loops. From 5 to 16 loops it lost 41 answers it already had and gained 3.
- **It goes back to old mistakes.** Of the 32 puzzles lost between 5 and 10 loops, 17 returned to the exact wrong answer given at 2 loops.
- **One-step truth-teller puzzles (yes or no):** 200 of 200 right at 3 loops, 162 at 10.
- **Two-step network and manager questions** peak around 5 or 6 loops, then slip.

This is not true everywhere. Five-step in-order puzzles stay about flat past 5 loops, and longer ones keep improving. All of these drops are at loop counts outside the model's training, except the truth-teller puzzles, which already slip at 5.

## 5. Simulated dynamic looping
**The rule:** loop until the model is 90% sure, then stop, with a maximum of 5. Nothing tells it how hard a puzzle is.

**This is a replay, not a live system.** I took the separate runs at 1, 2, 3, 4 and 5 loops and picked, for each question, the first one that was 90%+ sure. It is an estimate of what a model that stops itself could do.

On the 2,400 in-order puzzles:

| Puzzle steps | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Average loops used | 1.47 | 1.78 | 2.05 | 2.93 | 4.05 | 4.48 | 4.75 | 4.59 |
| % right | 100.0 | 100.0 | 98.7 | 90.7 | 82.3 | 48.0 | 30.3 | 19.7 |
| % right, always 4 loops | 100.0 | 100.0 | 100.0 | 99.7 | 77.3 | 36.7 | 20.7 | 15.3 |

It solved 1,709 of 2,400 using 7,833 loops in total. A fixed 4 loops solved 1,649 using 9,600. That is 60 more solved with 18% fewer loops. A fixed 5 loops solved more (1,772) but used 12,000.

The same rule on other questions, and with other thresholds:

| Questions | Stop when | % right | Average loops | Always 3 | Always 4 | Always 5 |
|---|---|---|---|---|---|---|
| Lookup puzzles, in order | 80% sure | 66.8 | 2.84 | 64.1 | 68.7 | 73.8 |
| Lookup puzzles, in order | 90% sure | 71.2 | 3.26 | 64.1 | 68.7 | 73.8 |
| Lookup puzzles, in order | 95% sure | 72.9 | 3.58 | 64.1 | 68.7 | 73.8 |
| Lookup puzzles, shuffled | 80% sure | 55.7 | 3.22 | 56.4 | 56.4 | 57.2 |
| Lookup puzzles, shuffled | 90% sure | 56.6 | 3.43 | 56.4 | 56.4 | 57.2 |
| Lookup puzzles, shuffled | 95% sure | 57.0 | 3.59 | 56.4 | 56.4 | 57.2 |
| MMLU-Pro | 80% sure | 52.6 | 3.09 | 53.0 | not run | 53.9 |
| MMLU-Pro | 90% sure | 53.4 | 3.58 | 53.0 | not run | 53.9 |
| MMLU-Pro | 95% sure | 53.8 | 3.92 | 53.0 | not run | 53.9 |

**It is not a general saving.** On shuffled puzzles and MMLU-Pro, the rule does about as well as always using 3 loops. It pays off when questions really differ in how many loops they need.

## 6. With thinking turned on
400 MMLU-Pro STEM questions. The model could write up to 16,384 tokens of reasoning at its default effort.

| Loops | 1 | 3 | 5 |
|---|---|---|---|
| Right (of 400) | 294 | 345 | 351 |
| Right, % | 73.5 | 86.3 | 87.8 |
| Tokens written | 1,898,826 | 1,129,273 | 1,026,091 |
| Tokens per right answer | 6,459 | 3,273 | 2,923 |
| Median tokens per question | 1,183 | 912 | 872 |
| Ran out of tokens | 81 | 27 | 21 |
| Times it wrote "Hmm" | 2,496 | 495 | 468 |
| Times it wrote "wait" | 1,639 | 849 | 715 |
| Times it wrote "actually" | 1,947 | 551 | 497 |

- **3 loops wrote 41% fewer tokens than 1 loop** (769,553 fewer) and got 51 more right. 5 loops wrote 46% fewer.
- **Most of the gain comes from finishing.** 60 answers were fixed from 1 to 3 loops, and 52 of those had run out of tokens at 1 loop. On the 313 questions both settings finished, scores were about equal (290 and 293 right), with 22% fewer tokens at 3 loops.
- **90% of the 1-loop "Hmm"s** come from the 81 questions it never finished.

By subject:

| Subject (80 each) | Right, 1 loop | Right, 3 loops | Right, 5 loops | Tokens, 1 loop | Tokens, 3 loops | Tokens, 5 loops |
|---|---|---|---|---|---|---|
| Chemistry | 63 | 74 | 70 | 374,336 | 228,139 | 226,200 |
| Computer science | 57 | 67 | 72 | 350,396 | 188,857 | 140,245 |
| Engineering | 37 | 57 | 63 | 679,613 | 423,721 | 401,273 |
| Math | 74 | 75 | 74 | 179,293 | 110,815 | 113,063 |
| Physics | 63 | 72 | 72 | 315,188 | 177,741 | 145,310 |

How many right answers were finished by each point:

| Right answers finished by token | 256 | 512 | 1,024 | 2,048 | 4,096 | 8,192 | 16,384 |
|---|---|---|---|---|---|---|---|
| 1 loop | 54 | 110 | 170 | 226 | 262 | 282 | 294 |
| 3 loops | 60 | 126 | 207 | 270 | 310 | 332 | 345 |
| 5 loops | 60 | 130 | 213 | 278 | 321 | 339 | 351 |

5 loops had more right answers by token 4,096 than 1 loop had by token 16,384.

### One question, two transcripts
`mmlupro-11727` asks for the convolution of *t* and *t²*. The answer is *t⁴/12*.

| | 1 loop | 3 loops |
|---|---|---|
| Tokens | 16,384 (the limit) | 610 |
| Time at measured speed | about 58 s | about 4.7 s |
| Wrote "t^4/12" | 910 times | 2 times |
| Final answer | none | correct |

Both transcripts are in `data/thinking_text.jsonl.gz`, and [this video](visuals/gemini/slower-per-token-replay.mp4) replays them. This is one striking case, not the typical one: on the median question, 3 loops writes about 23% fewer tokens but takes longer.

## 7. What a loop costs
| Loops | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 10 | 16 |
|---|---|---|---|---|---|---|---|---|---|
| One short answer, ms (median) | 30 | 38 | 47 | 57 | 67 | 78 | 97 | 116 | 178 |
| All 21,455 questions in batch, seconds | 125 | 204 | 281 | 360 | 437 | 515 | 671 | 827 | 1296 |

| Thinking on, 400 questions | 1 loop | 3 loops | 5 loops |
|---|---|---|---|
| Writing speed for one user, tokens/s | 281 | 131 | 85 |
| Whole batch, seconds | 464 | 600 | 827 |
| GPU energy, kJ | 159 | 204 | 279 |
| GPU energy per right answer, J | 541 | 590 | 795 |

Each token takes about twice as long at 3 loops as at 1. Even with 41% fewer tokens, 3 loops used **28% more GPU energy** for the 400 questions, or 9% more per right answer. The batch times and energy include a few very long answers at the end of each run, so treat them as rough.

## 8. Every other task
Facts that are already stored in the model barely move after 2 or 3 loops. Tasks with several dependent steps move the most.

<details><summary>Full table: 13 task types, all loop counts</summary>

| Task | Steps | Questions | Guessing | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 10 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Satellite rings (8 tables) | 1 | 200 | 13 | 95 | 95 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| Satellite rings (8 tables) | 2 | 200 | 13 | 45 | 64 | 89 | 90 | 94 | 95 | 94 | 92 | 94 |
| Satellite rings (8 tables) | 3 | 200 | 13 | 14 | 19 | 36 | 38 | 42 | 41 | 32 | 36 | 34 |
| Satellite rings (8 tables) | 4 | 200 | 13 | 12 | 14 | 15 | 15 | 16 | 13 | 15 | 16 | 16 |
| Satellite rings (8 tables) | 5 | 200 | 13 | 12 | 11 | 12 | 12 | 10 | 15 | 13 | 12 | 12 |
| Satellite rings (8 tables) | 6 | 200 | 13 | 13 | 15 | 14 | 13 | 15 | 14 | 13 | 12 | 11 |
| Satellite rings (8 tables) | 7 | 200 | 13 | 10 | 8 | 11 | 10 | 10 | 12 | 11 | 12 | 9 |
| Satellite rings (8 tables) | 8 | 200 | 13 | 15 | 16 | 16 | 18 | 15 | 14 | 17 | 13 | 15 |
| Satellite network (1 table) | 1 | 200 | 5 | 55 | 90 | 100 | 99 | 97 | 97 | 97 | 97 | 99 |
| Satellite network (1 table) | 2 | 200 | 5 | 7 | 17 | 46 | 55 | 58 | 62 | 56 | 49 | 41 |
| Satellite network (1 table) | 3 | 200 | 5 | 5 | 4 | 6 | 12 | 9 | 12 | 8 | 6 | 5 |
| Satellite network (1 table) | 4 | 200 | 5 | 5 | 3 | 3 | 3 | 3 | 3 | 2 | 2 | 3 |
| Satellite network (1 table) | 5 | 200 | 5 | 3 | 4 | 2 | 2 | 2 | 3 | 1 | 3 | 3 |
| Manager's manager | 1 | 200 | 5 | 83 | 93 | 89 | 92 | 89 | 90 | 88 | 88 | 86 |
| Manager's manager | 2 | 200 | 5 | 19 | 31 | 56 | 59 | 60 | 52 | 48 | 45 | 42 |
| Manager's manager | 3 | 200 | 5 | 11 | 11 | 17 | 21 | 22 | 20 | 20 | 20 | 22 |
| Manager's manager | 4 | 200 | 5 | 14 | 9 | 13 | 12 | 16 | 16 | 15 | 14 | 16 |
| Manager's manager | 5 | 200 | 5 | 10 | 13 | 16 | 14 | 14 | 16 | 17 | 13 | 13 |
| Python, 8 dictionaries | 1 | 300 | 13 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| Python, 8 dictionaries | 2 | 300 | 13 | 89 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| Python, 8 dictionaries | 3 | 300 | 13 | 39 | 85 | 98 | 99 | 100 | 100 | 99 | 99 | 100 |
| Python, 8 dictionaries | 4 | 300 | 13 | 14 | 24 | 63 | 70 | 74 | 79 | 82 | 84 | 80 |
| Python, 8 dictionaries | 5 | 300 | 13 | 16 | 13 | 28 | 31 | 32 | 34 | 40 | 43 | 39 |
| Python, 8 dictionaries | 6 | 300 | 13 | 14 | 13 | 12 | 11 | 13 | 16 | 16 | 19 | 17 |
| Python, 8 dictionaries | 7 | 300 | 13 | 13 | 13 | 16 | 15 | 17 | 17 | 19 | 18 | 20 |
| Python, 8 dictionaries | 8 | 300 | 13 | 12 | 12 | 15 | 16 | 14 | 13 | 15 | 15 | 14 |
| Python, 1 dictionary | 1 | 200 | 6 | 16 | 68 | 81 | 82 | 88 | 91 | 87 | 91 | 86 |
| Python, 1 dictionary | 2 | 200 | 6 | 9 | 8 | 15 | 21 | 20 | 19 | 21 | 20 | 17 |
| Python, 1 dictionary | 3 | 200 | 6 | 7 | 3 | 8 | 8 | 7 | 6 | 6 | 7 | 7 |
| Python, 1 dictionary | 4 | 200 | 6 | 5 | 3 | 7 | 8 | 6 | 6 | 8 | 6 | 7 |
| Python function calls | 1 | 200 | 20 | 61 | 76 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| Python function calls | 2 | 200 | 20 | 51 | 63 | 72 | 72 | 77 | 76 | 81 | 83 | 80 |
| Python function calls | 3 | 200 | 20 | 40 | 43 | 68 | 68 | 66 | 65 | 66 | 67 | 68 |
| Python function calls | 4 | 200 | 20 | 35 | 34 | 48 | 49 | 50 | 50 | 51 | 49 | 50 |
| Python function calls | 5 | 200 | 20 | 23 | 26 | 41 | 44 | 43 | 46 | 40 | 38 | 38 |
| Python function calls | 6 | 200 | 20 | 28 | 28 | 36 | 38 | 39 | 37 | 39 | 39 | 42 |
| Python function calls | 8 | 200 | 20 | 25 | 26 | 42 | 42 | 44 | 42 | 36 | 35 | 30 |
| Running arithmetic | 1 | 50 | 10 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| Running arithmetic | 2 | 300 | 10 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| Running arithmetic | 3 | 300 | 10 | 96 | 97 | 97 | 97 | 97 | 97 | 97 | 96 | 97 |
| Running arithmetic | 4 | 300 | 10 | 92 | 92 | 95 | 95 | 95 | 95 | 96 | 96 | 95 |
| Running arithmetic | 5 | 300 | 10 | 77 | 79 | 93 | 92 | 92 | 90 | 90 | 90 | 89 |
| Running arithmetic | 6 | 300 | 10 | 57 | 55 | 76 | 70 | 69 | 68 | 68 | 68 | 69 |
| Running arithmetic | 8 | 300 | 10 | 20 | 18 | 26 | 21 | 21 | 21 | 24 | 24 | 24 |
| Running arithmetic | 10 | 300 | 10 | 14 | 17 | 18 | 16 | 17 | 19 | 19 | 19 | 18 |
| Ball swaps | 1 | 100 | 20 | 12 | 23 | 32 | 29 | 25 | 25 | 21 | 22 | 25 |
| Ball swaps | 2 | 100 | 20 | 8 | 11 | 18 | 20 | 19 | 24 | 23 | 22 | 24 |
| Ball swaps | 3 | 100 | 20 | 19 | 21 | 21 | 23 | 26 | 24 | 26 | 25 | 20 |
| Ball swaps | 4 | 100 | 20 | 20 | 13 | 19 | 13 | 17 | 18 | 18 | 17 | 17 |
| Ball swaps | 6 | 100 | 20 | 14 | 18 | 22 | 16 | 23 | 24 | 19 | 19 | 17 |
| Ball swaps | 8 | 100 | 20 | 20 | 18 | 17 | 15 | 19 | 19 | 21 | 17 | 18 |
| Truth-tellers and liars | 1 | 200 | 50 | 64 | 95 | 100 | 100 | 94 | 95 | 79 | 81 | 84 |
| Truth-tellers and liars | 2 | 200 | 50 | 58 | 56 | 55 | 59 | 67 | 68 | 70 | 70 | 65 |
| Truth-tellers and liars | 3 | 200 | 50 | 49 | 50 | 51 | 47 | 47 | 53 | 48 | 44 | 42 |
| Truth-tellers and liars | 4 | 200 | 50 | 53 | 58 | 52 | 54 | 49 | 51 | 50 | 51 | 48 |
| Facts from memory, chained | 1 | 160 | 20 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |
| Facts from memory, chained | 2 | 160 | 20 | 83 | 95 | 96 | 96 | 95 | 95 | 96 | 95 | 96 |
| Facts from memory, chained | 3 | 160 | 20 | 78 | 85 | 94 | 94 | 94 | 93 | 93 | 94 | 93 |
| Country facts, chained | 1 | 240 | 20 | 98 | 98 | 98 | 98 | 98 | 98 | 98 | 99 | 99 |
| Country facts, chained | 2 | 240 | 20 | 93 | 98 | 99 | 100 | 100 | 100 | 100 | 100 | 100 |
| MMLU trivia subjects | 1 | 1345 | 25 | 75 | 81 | 82 | 81 | 81 | 81 | 81 | 81 | 81 |
| PopQA obscure trivia | 1 | 1000 | 20 | 41 | 44 | 45 | 44 | 44 | 44 | 44 | 44 | 45 |

"Guessing" is the score from picking at random. Known problems with individual tasks are listed in the [data guide](data/README.md#known-limits).

</details>

---

# Limits
- **This does not compare looped and non-looped models.** It is one looped model at different settings.
- **1 loop is not a normal model.** This one was mostly trained at 3 loops, so part of every 1 to 3 gain is a return to its usual setting. The gains from 3 to 5 and from 5 to 10 avoid that problem.
- **I only tested this one model.** Other looped models may behave differently.
- **More loops cost more** time and energy per token.
- **Dynamic looping here is simulated** from separate runs.
- **One run per question.** Decoding is greedy and the repeat run matched exactly, but this is one checkpoint and one set of prompts.
- More limits, and every column explained: [data/README.md](data/README.md).

# Check it yourself
No GPU, no installs:

```bash
python3 code/check_numbers.py    # recomputes the main numbers and stops if one is off
python3 code/tables.py           # prints every table on this page
```

# Rerun it
You need one H100 (80 GB) and Docker.

```bash
mkdir -p ~/work && cp code/*.py data/pilot/*.gz ~/work/ && cp code/*.sh ~/ && chmod +x ~/*.sh
~/setup.sh                                  # model + pinned vLLM image
~/dl/bin/python ~/work/facts.py             # trivia questions
~/final.sh                                  # 21,455 questions at 9 loop counts
~/hard.sh                                   # MMLU-Pro and BIG-Bench Hard
~/think.sh                                  # the 400 thinking questions
```

I tidied these steps after the run and have not retested them on a fresh machine. If something breaks, please open an issue.

# What's here
| Folder | Contents |
|---|---|
| `code/` | Question generators, runner, scoring, tables and number checks |
| `data/` | Every question, answer and probability, plus the full thinking transcripts |
| `visuals/` | Images and videos. `blue/` is drawn from `data/` by `src/`; `codex/` and `gemini/` were made with those tools |

To redraw the `blue/` set: `cd visuals/src && npm install && pip install playwright && playwright install chromium`, then `THEME=blue python3 scale.py` (needs ffmpeg).

# Credits
- **[Thinking Machines](https://thinkingmachines.ai/news/inkling-2-mini/)** built and released the model. They also published a similar lookup test first, and the finding that recalling facts barely depends on loops.
- **[NVIDIA Dory 2.0](https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory2.0-4B-GGUF)** reports a similar pattern on a different looped model: gains that flatten as loops increase.
- Stopping early when a model is confident is an existing research idea, including for looped models ([1](https://arxiv.org/abs/2607.20519), [2](https://arxiv.org/abs/2609.15160)).
- Questions come from MMLU-Pro, MMLU, BIG-Bench Hard and PopQA, under their own licenses. The puzzles were generated for this project.

Code is MIT licensed.
