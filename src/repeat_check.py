"""Read the same calls several times with each acknowledgment prompt, to see how steady the verdicts are: the failing calls from calls 1 to 50
five times, and the other dev calls twice. Needs requirements-judges.txt and the Claude command line, signed in.

Usage: python src/repeat_check.py acknowledgment_start acknowledgment     (any prompt in judges/prompts or judges/results)
Writes judges/results/new_repeat_check.csv"""
import csv, sys
from concurrent.futures import ThreadPoolExecutor

import dspy

from judge_model import ClaudeCLI, load_prompt, make, transcript
from metrics import JUDGED, labels, split
from paths import JUDGES


def main():
    names = sys.argv[1:] or ["acknowledgment_start", "acknowledgment"]
    dspy.configure(lm=ClaudeCLI())
    programs, parts = {n: make(load_prompt(n)) for n in names}, split()
    failing = labels(JUDGED["acknowledgment"]) & set(parts["train"] + parts["dev"])
    other = [i for i in parts["dev"] if i not in failing]
    jobs = [(n, i, k) for n in names for i, times in [(i, 5) for i in sorted(failing)] + [(i, 2) for i in other] for k in range(1, times + 1)]
    with ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(lambda j: [*j, programs[j[0]](transcript=transcript("first_run", j[1])).verdict], jobs))
    with open(JUDGES / "results/new_repeat_check.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([["prompt", "call_id", "reading", "verdict"], *rows])
    for n in names:
        mine = [r for r in rows if r[0] == n]
        bad, rest = [r for r in mine if r[1] in failing], [r for r in mine if r[1] not in failing]
        print(n, "| failing calls caught:", sum(r[3] == "fail" for r in bad), "of", len(bad), "| other calls passed:", sum(r[3] == "pass" for r in rest), "of", len(rest))


if __name__ == "__main__":
    main()
