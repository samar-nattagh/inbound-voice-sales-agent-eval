# Evaluating an Inbound Voice Sales Agent

I tested a voice agent that answers a company's sales line, handles product questions, and books meetings. I ran 100 simulated calls, listened to every one, and grouped my notes into failure types. Then I fixed the agent, ran the same 100 callers again, and compared the two runs with code checks and two LLM judges.

Read the [full case study](https://quiltingpoint.one/case-studies/evaluating-an-inbound-voice-sales-agent). This repo has the data, prompts and code behind it.

All proprietary details have been removed. The company, its products, and the callers are made up.

## Results

Calls each judge failed, out of 100:

| | Before the fixes | After the fixes |
|---|---|---|
| **Pushing a meeting** on a caller who isn't ready for one | 31 | 10 |
| **Not acknowledging** that the offered times don't fit the caller | 22 | 5 |

How often the judges agreed with my labels, on 50 test calls they weren't tuned on:

| | Pass | Fail |
|---|---|---|
| **Pushing meetings** | 33 of 33 | 16 of 17 |
| **Acknowledgment** | 36 of 38 | 10 of 12 |

Pass is the true positive rate: of the calls that passed, how many the judge also passed. Fail is the true negative rate: of the calls I marked as failures, how many the judge also failed.

## Limits

- The second run has no human labels. Its numbers are the judges' verdicts, and the judges make mistakes.
- I was the only person who labeled the first run.
- The judges read transcripts, which weren't always accurate and sometimes had messages out of order.

More in [limitations.md](docs/limitations.md).

## What's in the repo

| Path | What it holds |
|---|---|
| `data/first_run/`, `data/second_run/` | Transcripts of all 200 calls, 100 before the fixes and 100 after |
| `data/annotations/` | My notes on each call in the first run, and which calls show each failure type |
| `data/simulation_design/` | Weights, combinations, caller goals and the caller prompt |
| `judges/` | The judge prompts, the train, dev and test split, and every verdict with its reason |
| `notebooks/evaluation.ipynb` | The whole evaluation, step by step, with outputs |
| `src/` | The scripts |

The details are in `docs/`:

- [simulation_design.md](docs/simulation_design.md): how the 100 calls were weighted
- [failure_types.md](docs/failure_types.md): what went wrong in the calls
- [agent_fixes.md](docs/agent_fixes.md): how each issue was handled
- [judges.md](docs/judges.md): how the judges were built and tested
- [results.md](docs/results.md): all the numbers for both runs

The audio, the agent's own prompt, the scripts that drove the call simulator and the script that drew the 100 combinations are not included. The caller prompt leaves out three example calls.

## How to run it

You can read the notebook on GitHub without running anything. Run it if you want to check the numbers yourself. It works out the results again from the transcripts, my labels and the saved verdicts. It makes no calls, uses no model and needs no API key.

```
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebooks/evaluation.ipynb
```

If you want to score the transcripts again with the judges, see [Running the judges again](docs/judges.md#running-the-judges-again). That part needs the Claude command line.

The scripts and judge prompts were written with help from Claude.
