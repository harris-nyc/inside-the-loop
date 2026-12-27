# Data guide

One model (thinkingmachines/TML-d24-varloop-research, 26.4B parameters), frozen weights. The only thing changed between runs is how many times its 12 middle layers loop (1-16). The model must answer in exactly ONE output token, with no reasoning written out.

- Checkpoint revision: `bb6c158ff24e109820aeff6af9d5164f0f434398`
- Engine: vLLM 0.36.0rc1.dev845, one Lambda H100 PCIe, Dec 25, 2026
- Trained on 1-5 loops, mostly 3; reinforcement learning at 3 only. 6+ loops is outside training.
- Greedy decoding, one run per question per loop count (a full benchmark repeat at 1 and 3 loops gave identical answers). Every loop count answers the same questions, so compare them pairwise.

## Files
| File | What it holds |
|---|---|
| `answers_main.csv.gz` | 193,095 answers: 21,455 questions x loops 1,2,3,4,5,6,8,10,16 |
| `answers_benchmarks.csv.gz` | 33,165 answers: 6,633 MMLU-Pro and BIG-Bench Hard questions x loops 1,2,3,5,10 |
| `questions_*.jsonl.gz` | Full prompts, valid answers, correct answer, and `meta` (true solution path, answer options) |
| `probabilities_*.jsonl.gz` | Probability of every valid answer, per question, per loop count |
| `summary_*.csv` | Accuracy by task, format, steps and loops |
| `latency_throughput.csv` | Batch time for all 21,455 questions, and median time for one request |
| `answers_thinking.csv.gz`, `thinking_text.jsonl.gz` | 400 MMLU-Pro STEM questions (80 each: math, physics, chemistry, engineering, computer science) with thinking ON, at 1, 3, 5 loops |
| `thinking_cost.csv` | Tokens, time and GPU energy for those runs. `wall_s` and `energy_kj` cover the whole batch of 400, and are inflated by a few very long answers at the end. `solo_tok_s` = speed for one user. `one_token_*` = 3,000 one-token heist answers |
| `repeat_run.csv.gz` | All 6,633 benchmark questions run again at 1 and 3 loops in shuffled order |
| `pilot/` | Questions from the two pilot rounds. The final run avoids repeating them |
| `loop_count_check.json` | Counted layer calls, proving the loop setting took effect |

## Columns in answers_*.csv.gz
- `steps`: how many dependent steps the question needs (1 for benchmarks and trivia).
- `predicted` / `correct`: the most likely *valid* answer (forced choice). This is the main score.
- `raw_token` / `raw_correct`: the token the model would output with no constraint. Differs mostly when the model is unsure and starts formatting instead. On BIG-Bench Hard it often writes "(" first, so raw scores there are misleading.
- `p_correct`, `p_predicted`: probabilities, not renormalized. `p_all_valid`: total probability on valid answers. 0 can mean "outside the top 200 tokens".

## Tasks
| Task | What it is | Formats |
|---|---|---|
| heist | Follow a trail through lookup tables; always 8 tables, only the first `steps` matter | both = tables shuffled (the main test, chosen before the run), ordered = in solving order, reversed = opposite order |
| relay | Same idea, told as satellite rings | both |
| satellite | One table of 20 "X sends to Y" links | both |
| org | "Who is Ana's manager's manager?" | both |
| pynest / pydict / pycalls | Python: 8 chained dictionaries / one dictionary in a loop / function calls | both |
| arith | Running add/subtract on a single digit | direct |
| cups | Five people swap a ball; 2 x `steps` swaps, half are decoys | names |
| liars | Truth-teller chain, Yes/No (50% guess) | direct |
| memchain | Real facts from memory: work, creator, birth country, capital. 40 works x 4 option sets, so rows are not independent | mc |
| factchain | Country, capital, currency, domain facts | mc |
| facts / popqa | 1,345 MMLU trivia-type questions / 1,000 obscure PopQA questions | mc |

"both" means the question is shown before and after the data. "direct" means after only.

## Known limits
- At 1 loop the model is running below the depth it was mainly trained at, so part of every 1 -> 3 gain is "back to its normal setting". The 5 -> 10 comparisons avoid this.
- `pycalls` at 5+ steps has a shortcut (the target chain is usually the longest), so don't read it as a depth test there.
- `pydict/both` shows only a generic question before the code, not the start value or step count, so it isn't comparable with the other "both" tasks.
- `org`: only people high enough in the chain can be the answer, so real chance is 1/(12 - steps), not 5%.
- `cups`: the ball never ends where it started, so guessing the start always scores 0.
- `relay`: over half the unconstrained outputs aren't valid answers; treat forced-choice scores at 3+ steps with care.
- 240 of the 1,345 `facts` questions (40 per subject) were also in the pilot. Ten of them also appear in MMLU-Pro. Nothing was tuned on them.
- Ordered, shuffled and Python puzzles were generated separately, so comparisons between formats are not on matched puzzles.
- BBH causal judgement has two pairs of identical questions with opposite labels, inherited from the dataset.
- In the data files, the order of `candidates` can give away the answer for `pycalls`, `satellite` and `pydict`. The model never saw that order. Shuffle it before reusing these as a test.
- `memchain` and `factchain` repeat works/countries; `arith` at 1 step has only 50 questions.

## Corrections and notes
- Dec 25: thinking scores counted 11 cut-off answers as correct (298/349/354). Fixed to 294/345/351. Found by two independent AI reviews (Gemini 4 Neon and Codex).
- Dec 25: four chance-level `relay` cells in `summary_main.csv` were up to 1 point high. Fixed. Found by the same two reviews.
- One model, one checkpoint. The 1-loop setting is NOT a fair stand-in for a normal non-looped model, because this one was mostly trained at 3 loops.
- Task formats and difficulty were picked on separate pilot questions, using accuracy at 3 loops.
- Thinking Machines already published a similar lookup test, and that factual recall barely depends on loops.
- More loops cost more compute per token. Nothing here says looping is free.
