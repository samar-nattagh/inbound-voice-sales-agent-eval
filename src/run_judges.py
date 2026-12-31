"""Score both runs with both judges: 400 model calls in all, one transcript per call. The saved results were made this way.
Needs requirements-judges.txt and the Claude command line, signed in.
Safe to stop and start again: finished calls are skipped. Never touches the saved results.

Usage: python src/run_judges.py                                  everything
       python src/run_judges.py --judge pushing --run second_run --limit 5
Writes judges/results/new_verdicts.csv"""
import argparse, csv
from concurrent.futures import ThreadPoolExecutor, as_completed

import dspy

from code_checks import call_ids
from judge_model import ClaudeCLI, load_prompt, make, transcript
from metrics import JUDGED
from paths import JUDGES, RUNS


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--judge", choices=list(JUDGED))
    a.add_argument("--run", choices=list(RUNS))
    a.add_argument("--limit", type=int)
    a = a.parse_args()
    dspy.configure(lm=ClaudeCLI())
    path, done = JUDGES / "results/new_verdicts.csv", set()
    if path.exists():
        with open(path, newline="", encoding="utf-8") as f:
            done = {(r["judge"], r["run"], int(r["call_id"])) for r in csv.DictReader(f)}
    programs = {j: make(load_prompt(j)) for j in ([a.judge] if a.judge else JUDGED)}
    jobs = [(j, r, i) for j in programs for r in ([a.run] if a.run else RUNS) for i in call_ids(r)[: a.limit]]
    todo = [job for job in jobs if job not in done]

    def one(job):
        judge, run, i = job
        p = programs[judge](transcript=transcript(run, i))
        return [judge, run, i, p.verdict, p.reason]

    missed = 0
    with open(path, "a", newline="", encoding="utf-8") as f, ThreadPoolExecutor(6) as pool:
        w = csv.writer(f)
        if f.tell() == 0:
            w.writerow(["judge", "run", "call_id", "verdict", "reason"])
        for result in as_completed([pool.submit(one, job) for job in todo]):
            try:
                w.writerow(result.result())
                f.flush()
            except Exception as e:
                missed += 1
                print("not scored:", str(e)[:200])
    print(f"scored {len(todo) - missed} of {len(todo)}, {len(jobs) - len(todo)} already done, saved in {path.name}")


if __name__ == "__main__":
    main()
