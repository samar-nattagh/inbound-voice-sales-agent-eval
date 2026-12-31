"""Code checks on the caller objectives. A second language model reviewed the meaning; this handles format and leaked details.
Usage: python src/check_objectives.py     exits with code 1 if any objective fails"""
import json, re, sys

import pandas as pd

from paths import DESIGN

PRODUCT_WORDS = {
    "Servers": ["server"], "SummitLink Router": ["summitlink"],
    "Preventive maintenance plan": ["preventive", "maintenance"],
    "Priority Care program": ["priority care"], "Guided Installation": ["guided installation", "installation"],
}
LEAKS = [  # given to the buyer separately (the details paragraph), so they stay out of the objective
    (r"@|\bemail address\b", "an email address"), (r"time ?zone", "a time zone"), (r"co-?workers?|colleagues?", "a colleague"),
    (r"\b(?:mon|tues|wednes|thurs|fri|satur|sun)day\b|\b(?:morning|afternoon|tomorrow)\b", "a meeting time"),
    (r"\d", "a number"),
]
CUSTOMER = r"(?<!prospective )Tarnwell customer|existing customer|current customer"
RULES_OUT_MEETING = (r"no scheduling|without scheduling|rather than (?:schedul|book|a meeting)|instead of (?:a meeting|schedul|book)|"
                     r"(?:no|not a) meeting|skip the meeting|(?:don't|do not|doesn't) want (?:to (?:schedule|book)|a meeting)")


def sentences(t):
    return [s for s in re.split(r"(?<=[.!?])\s+", t.strip()) if s]


def problems(p, o):
    """Reasons an objective fails the deterministic checks. p has first_name, last_name, product, intent and name_difficulty."""
    why = []
    n = len(sentences(o))
    if not 2 <= n <= 4: why.append(f"{n} sentences")
    if not re.search(r"\byou(?:r|'re)?\b", o, re.I): why.append("not second person")
    if "tarnwell" not in o.lower(): why.append("no company name")
    if f"{p.first_name} {p.last_name}" not in o: why.append("name not exact")
    if not any(w in o.lower() for w in PRODUCT_WORDS[p["product"]]): why.append("product missing")
    if "?" in o: why.append("contains a question")
    if '"' in o: why.append("quotation marks")
    if re.search(CUSTOMER, o): why.append("cast as an existing customer")
    if p.intent != "Research only" and re.search(RULES_OUT_MEETING, o, re.I): why.append("rules out a meeting for a caller who books")
    why += [f"mentions {what}" for pattern, what in LEAKS if re.search(pattern, o, re.I)]
    if p.name_difficulty != "Easy" and "spell" not in o.lower(): why.append("no spelling behavior")
    return why


def load_tuples():
    return pd.read_csv(DESIGN / "tuples.csv").set_index("call_id").sort_index()


def load_objectives():
    rows = [json.loads(line) for line in (DESIGN / "objectives.jsonl").read_text(encoding="utf-8").splitlines()]
    return {r["call_id"]: r for r in rows}


def main():
    tuples, objectives = load_tuples(), load_objectives()
    bad = {i: (problems(row, objectives[i]["objective"]) if i in objectives else ["missing"]) for i, row in tuples.iterrows()}
    bad = {i: why for i, why in bad.items() if why}
    print(f"tuples {len(tuples)}, objectives {len(objectives)}, failing the code checks {len(bad)}")
    for i, why in bad.items():
        print(i, why)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
