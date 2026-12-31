"""Tune the acknowledgment judge's prompt with DSPy GEPA.
It learns from my notes and labels on the 25 train calls and scores every version on the 25 dev calls. The version with the best dev score wins. It never reads the test calls.
Failing calls are repeated so they count about as much as the others.
Needs requirements-judges.txt and the Claude command line, signed in.

Usage: python src/tune_judge.py          (or a smaller budget in metric calls: python src/tune_judge.py 60)
Writes each version to judges/results/new_candidate_N.txt, with the dev scores in new_candidates.json. Version 0 is the starting prompt.
When versions tie on dev, compare them with src/repeat_check.py."""
import json, sys

import dspy
from dspy.teleprompt import GEPA

from judge_model import ClaudeCLI, load_prompt, make, transcript
from metrics import JUDGED, labels, notes_for_prompts, split
from paths import JUDGES

BUDGET = 520


def examples(ids, failing):
    out = [dspy.Example(transcript=transcript("first_run", i), verdict="fail" if i in failing else "pass", n=i).with_inputs("transcript") for i in ids]
    bad = [e for e in out if e.verdict == "fail"]
    weight = max(1, round((len(out) - len(bad)) / len(bad)))
    return out + bad * (weight - 1)


def main():
    budget = int(sys.argv[1]) if len(sys.argv) > 1 else BUDGET
    parts, failing = split(), labels(JUDGED["acknowledgment"])
    train, dev = parts["train"], parts["dev"]
    notes = notes_for_prompts()[train + dev]
    lm = ClaudeCLI(reuse=5)
    dspy.configure(lm=lm)

    def metric(gold, pred, trace=None, pred_name=None, pred_trace=None):
        if pred.verdict == gold.verdict:
            feedback = "Correct."
        elif gold.verdict == "fail":
            feedback = (f"Wrong: you said pass, but the annotator marked this call as showing this failure. The note: {notes[gold.n][-500:]} "
                        f"Your reason was: {pred.reason} Find the line the annotator means and make the instructions cover it.")
        else:
            feedback = (f"Wrong: you said fail, but the annotator didn't label this call with this failure. Your reason was: {pred.reason} "
                        "Check whether the line you quoted really matches the definition.")
        return dspy.Prediction(score=float(pred.verdict == gold.verdict), feedback=feedback)

    print("train", len(train), "failing", len(failing & set(train)), "| dev", len(dev), "failing", len(failing & set(dev)), flush=True)
    optimizer = GEPA(metric=metric, max_metric_calls=budget, reflection_lm=lm, num_threads=6, track_stats=True, seed=0, reflection_minibatch_size=6)
    best = optimizer.compile(make(load_prompt("acknowledgment_start")), trainset=examples(train, failing), valset=examples(dev, failing))
    d = best.detailed_results
    for n, c in enumerate(d.candidates):
        (JUDGES / f"results/new_candidate_{n}.txt").write_text(c.signature.instructions + "\n", encoding="utf-8")
    rows = [{"dev_score": s, "instructions": c.signature.instructions} for c, s in zip(d.candidates, d.val_aggregate_scores)]
    (JUDGES / "results/new_candidates.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print("model calls", lm.calls, "| dev score of each candidate", [round(s, 3) for s in d.val_aggregate_scores])


if __name__ == "__main__":
    main()
