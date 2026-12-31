"""Every judge number in the README, the docs and the notebook is calculated here, from the CSV files.

A judge is compared with my labels on first_run only. second_run has no human labels.
  TPR (true positive rate): of the calls that pass, the share the judge also passed.
  TNR (true negative rate): of the calls that fail, the share the judge also failed.
Positive means pass. Only failures were labeled, so a call without a failure's label is counted as a pass for that judge.
Usage: python src/metrics.py"""
import json, re

import pandas as pd

from paths import ANNOTATIONS, JUDGES

JUDGED = {"pushing": "Pushing a meeting", "acknowledgment": "Not acknowledging the caller"}
COUNTS = ["passing calls", "judge passed (TP)", "judge failed (FN)", "failing calls", "judge failed (TN)", "judge passed (FP)"]


def labels(failure_type):
    """The calls labeled with one failure type."""
    f = pd.read_csv(ANNOTATIONS / "failure_labels.csv")
    return set(f[f.failure_type == failure_type].call_id)


def split():
    """{"train": calls, "dev": calls, "test": calls}. Train and dev are calls 1 to 50 in listening order, test is calls 51 to 100."""
    return json.loads((JUDGES / "split.json").read_text(encoding="utf-8"))


def notes_for_prompts():
    """My notes by call id, for writing and tuning the judge prompts. Sentences starting "Pushy:" or "Not acknowledged:" were added when the
    labels were checked, so they are left out here."""
    n = pd.read_csv(ANNOTATIONS / "call_notes.csv").set_index("call_id").note.fillna("")
    added = r"\s*\b(Pushy|Not acknowledged): .*$"
    return n.map(lambda t: re.sub(added, "", t, flags=re.S).strip() or "(no note)")


def verdicts():
    return pd.read_csv(JUDGES / "results/verdicts.csv")


def score(verdict, judge, calls):
    """Counts for one judge on a set of first_run calls. verdict: Series of 'fail' or 'pass' by call id."""
    failing, pool = labels(JUDGED[judge]), set(calls)
    fails, passes = pool & failing, pool - failing
    failed = {i for i in pool if verdict[i] == "fail"}
    tp, tn = len(passes - failed), len(fails & failed)
    return {"passing calls": len(passes), "judge passed (TP)": tp, "judge failed (FN)": len(passes) - tp, "failing calls": len(fails),
            "judge failed (TN)": tn, "judge passed (FP)": len(fails) - tn, "TPR": tp / len(passes), "TNR": tn / len(fails)}


def validation(*parts):
    """Each judge against the labels on the named parts of the split, such as validation("test") or validation("train", "dev")."""
    v, s = verdicts(), split()
    calls, first = [i for p in parts for i in s[p]], v[v.run == "first_run"]
    return pd.DataFrame({j: score(first[first.judge == j].set_index("call_id").verdict, j, calls) for j in JUDGED}).T.astype({c: int for c in COUNTS})


def change():
    """Calls each judge failed, out of 100, in each run."""
    v = verdicts()
    t = v[v.verdict == "fail"].groupby(["judge", "run"]).size().unstack("run", fill_value=0).reindex(list(JUDGED))
    t["change (points)"] = t.second_run - t.first_run
    return t


if __name__ == "__main__":
    pd.set_option("display.width", 220); pd.set_option("display.max_columns", 20)
    print("\ntest: calls 51 to 100\n", validation("test").round(2))
    print("\ntrain and dev: calls 1 to 50\n", validation("train", "dev").round(2))
    print("\nfirst_run against second_run\n", change())
