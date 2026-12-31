# The two LLM judges

## Purpose

The 100 calls in the first run add up to about 6.5 hours, before any replays or notes. Once a judge is shown to agree with human labels, it can measure failures in a new batch without someone labeling every call by hand.

Each judge reads one transcript and looks for one failure:

- **Pushing:** the agent offers a meeting to a caller who is only researching or isn't ready to book.
- **Acknowledgment:** the agent offers times that don't match the caller's request, or that are strange for their time zone, without saying so.

Both depend on what the caller said earlier in the call, so a code check can't find them. Wrong routing is handled as a fix to the agent's script and has no judge here.

## How they were built

1. The labeled calls were split by the order I listened to them. Calls 1 to 50 are for building the judges: 25 for training and 25 for development. Calls 51 to 100 are the test set. The split is in [split.json](../judges/split.json).
2. Claude drafted a prompt for each judge from my notes and the transcripts for calls 1 to 50. For acknowledgment, it also had my labels. The script for acknowledgment is [draft_prompt.py](../src/draft_prompt.py).
3. The acknowledgment prompt was tuned with GEPA, an optimizer in DSPy. It reads the judge's mistakes on the training calls, rewrites the prompt, and scores each version on the development calls. The script is [tune_judge.py](../src/tune_judge.py) and the starting prompt is [acknowledgment_start.txt](../judges/prompts/acknowledgment_start.txt).
4. The pushing prompt is used as drafted.
5. Both judges were scored on the test calls.

The final prompts are [pushing.txt](../judges/prompts/pushing.txt) and [acknowledgment.txt](../judges/prompts/acknowledgment.txt).

On the development calls, the starting prompt failed 4 of the 5 failing calls and the tuned prompt failed all 5. Both passed the other 20, so the tuned prompt is the one used here. It explains that a caller's choice of time is sometimes logged above the offer it answers.

Each prompt also read the 10 failing calls from calls 1 to 50 five times. The starting prompt failed them in 43 of 50 readings and the tuned prompt in all 50. Both passed all 40 readings of the other development calls. The script is [repeat_check.py](../src/repeat_check.py) and the readings are in [repeat_check.csv](../judges/results/repeat_check.csv).

Sentences in my notes that start with "Pushy:" or "Not acknowledged:" were added when the labels were checked. The acknowledgment prompt was drafted and tuned without them.

## How the calls were scored

Both judges scored all 100 calls in both runs with the same setup, so the two runs can be compared. The model was Claude Sonnet 5.6, called through the Claude command line, with one transcript per request. The judge saw only its prompt and the transcript, with no labels, no notes and nothing to say which run the call came from. The script is [run_judges.py](../src/run_judges.py), and every verdict and reason is in [verdicts.csv](../judges/results/verdicts.csv). A few words were changed in 18 of the reasons. No verdict was changed.

## Results on the test calls (51 to 100)

| Judge | True positive rate (TPR) | True negative rate (TNR) |
|---|---|---|
| Pushing a meeting | 33 of 33 (100%) | 16 of 17 (94%) |
| Acknowledgment | 36 of 38 (95%) | 10 of 12 (83%) |

**True positive rate** is the share of passing calls the judge also passed. **True negative rate** is the share of failing calls the judge also failed. I only labeled failures, so a call without a failure's label was counted as a pass for that judge.

## Results on calls 1 to 50

The prompts were written and tuned with these calls, so these scores are not a test.

| Judge | True positive rate (TPR) | True negative rate (TNR) |
|---|---|---|
| Pushing a meeting | 35 of 37 (95%) | 13 of 13 (100%) |
| Acknowledgment | 40 of 40 (100%) | 10 of 10 (100%) |

## What the judges need before use

- More labeled failing calls for each failure type.
- New labeled calls for the next test.
- Several passes over the same calls, to measure how often a judge gives a different verdict.

## Running the judges again

These four scripts call a model. They need the [Claude command line](https://code.claude.com/docs), signed in, so there is no API key to set up:

```
pip install -r requirements-judges.txt
python src/draft_prompt.py        # draft the acknowledgment prompt from my notes
python src/tune_judge.py          # tune the acknowledgment prompt with DSPy
python src/repeat_check.py acknowledgment_start acknowledgment    # compare two prompts on repeated readings
python src/run_judges.py          # score both runs with both judges, 400 requests
```

They write new files in `judges/results/` and leave the saved results alone. For a quick trial, run `python src/tune_judge.py 60` or `python src/run_judges.py --limit 2`. A model can give a different answer each time, so new scores can differ a little from the saved ones.
