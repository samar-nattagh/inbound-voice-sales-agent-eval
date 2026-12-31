"""Build the 100 caller cases from the tuples, the objectives and the caller prompt. Deterministic, no language model.

Each caller gets a made-up company and work email, seeded by the call id so a call always gets the same ones. Five callers
withhold theirs. Callers who book also get a time zone and a description of how they behave when asked for a day and time.
Time styles are written as behavior, never as lines to say.

Usage: python src/build_cases.py            check every case and write data/simulation_design/cases.jsonl
       python src/build_cases.py --show 4   print the full prompt for one caller"""
import json, random, re, sys

import pandas as pd

from check_objectives import load_objectives, load_tuples, problems as objective_problems
from paths import DESIGN

NO_MEETING = "No meeting"

PREFIXES = ["Brightwave", "Larkspur", "Tamarack", "Westfield", "Ridgeline", "Harborview", "Oakmont", "Cedarbrook", "Clearwater", "Ironwood",
            "Bluepeak", "Stonebridge", "Fairhaven", "Northgate", "Redwood", "Silverline", "Kingsley", "Alder", "Pinecrest", "Lakeshore",
            "Foxhall", "Maplewood", "Eastgate", "Highland", "Riverbend", "Windmere", "Copperfield", "Greenhollow", "Marlowe", "Thornfield"]
SUFFIXES = {
    "Financial services": ["Capital", "Financial", "Trust", "Partners"], "Healthcare": ["Health", "Medical", "Care", "Clinics"],
    "Media streaming": ["Media", "Studios", "Streaming", "Broadcasting"], "Manufacturing": ["Manufacturing", "Industries", "Works", "Fabrication"],
    "Higher education": ["University", "College", "Institute"],
}
EMAIL_FORMS = [("{first}.{last}", 45), ("{f}{last}", 30), ("{first}{l}", 10), ("{first}", 15)]

# How each time style plays out once the assistant asks "a day and time in mind, or the next available slot?". Behavior, not phrases.
TIME_BEHAVIOR = {
    "Next available slot": "You have no day or time in mind and want the soonest slot, so when the assistant asks about a day and time, say so "
                           "and take the first time it offers that works for you.",
    "Rough window, asks what's open": "You have no exact time in mind, only a rough window that suits you, which you choose yourself. When the "
                                      "assistant asks about a day and time, give that window, ask what is open in it, and pick from what it offers.",
    "Specific day and time": "You have one exact day and time in mind, which you choose yourself, and you say it when the assistant asks about a day "
                             "and time. If the assistant cannot offer exactly that, take the closest time it can.",
    "Outside business hours": "When the assistant asks about a day and time, you ask for one that is unlikely to be open, such as a time outside "
                                 "normal business hours. When the assistant says it is not available, ask what it can offer instead and pick from those options.",
    "Time zone outside the US": "You are outside the US, so say your time zone when asked, and when the assistant gives you times, check them against "
                                "your own clock and ask about anything that sounds off.",
}


def company_names(tuples):
    """One company per tuple, none repeated within an industry: each industry's prefix-suffix combinations are shuffled (seeded) and dealt out in tuple order."""
    out = {}
    for industry, rows in tuples.groupby("industry"):
        combos = [f"{p} {s}" for p in PREFIXES for s in SUFFIXES[industry]]
        assert len(combos) >= len(rows), f"not enough company names for {industry}"
        random.Random(f"companies|{industry}").shuffle(combos)
        out.update(zip(sorted(rows.index), combos))
    return out


def letters(text):
    return re.sub(r"[^a-z]", "", text.lower())


def details_for(tid, row, company):
    """The details one caller gives the assistant. The company and email are seeded by the tuple id, so a tuple always gets the same ones;
    everything about the meeting comes from the tuple itself."""
    rng = random.Random(f"details|{tid}")
    form = rng.choices([f for f, _ in EMAIL_FORMS], [w for _, w in EMAIL_FORMS])[0]
    first, last = letters(row.first_name), letters(row.last_name)
    local = form.format(first=first, last=last, f=first[0], l=last[0])
    if len(local) > 20:  # a very long name falls back to a shorter form of the address
        local = f"{first[0]}{last}" if len(last) < 20 else first
    domain = letters(company.split()[0]) + (".edu" if row.industry == "Higher education" else ".com")
    return {"shares": not row.withholds_company_and_email, "company": company, "email": f"{local}@{domain}", "books": row.time_style != NO_MEETING,
            "time_style": row.time_style, "time_zone": row.time_zone}


def zone_sentence(d):
    return f"You are in the {d['time_zone']} time zone."


def details_text(d):
    """The paragraph of the simulator prompt that gives the caller their details."""
    if d["shares"]:
        who = (f"You work at {d['company']}, and your work email is {d['email']}. Use them exactly as written when the assistant asks for them.")
    else:
        who = ("You would rather not give your company name or email address on this call. If the assistant asks for them, "
               "say politely that you would prefer not to share them, and carry on with the call.")
    if not d["books"]:
        return who
    return " ".join([who, zone_sentence(d), TIME_BEHAVIOR[d["time_style"]]])


def assemble(template, objective, row, d):
    return (template.replace("{{objective}}", objective).replace("{{first_name}}", row.first_name)
            .replace("{{last_name}}", row.last_name).replace("{{details}}", details_text(d)))


def details_problems(prompt, d, row):
    why = []
    if d["shares"] and (prompt.count(d["company"]) != 1 or prompt.count(d["email"]) != 1):
        why.append("the company or email is not in the prompt exactly once")
    if not d["shares"] and (d["company"] in prompt or d["email"] in prompt):
        why.append("the company or email is in the prompt of a caller who does not share them")
    if (row.time_style == NO_MEETING) != (row.intent == "Research only"):
        why.append("the time style does not fit the intent")
    if prompt.count(zone_sentence(d)) != (1 if d["books"] else 0):
        why.append("the time zone is not in the prompt exactly when the caller books")
    for style, text in TIME_BEHAVIOR.items():
        if prompt.count(text) != (1 if d["books"] and style == d["time_style"] else 0):
            why.append(f"the behavior text of '{style}' is not in the prompt exactly when it is this caller's style")
    if "{{" in prompt or prompt.count(f"Your name is {row.first_name} {row.last_name}.") != 1:
        why.append("the caller prompt is not filled in correctly")
    return why


def build():
    """Return (cases, prompts, problems)."""
    template = (DESIGN / "caller_prompt.md").read_text(encoding="utf-8")
    tuples, objectives = load_tuples(), load_objectives()
    companies = company_names(tuples)
    cases, prompts, bad = [], {}, {}
    for call_id, row in tuples.iterrows():
        o = objectives[call_id]
        why = objective_problems(row, o["objective"]) + ([] if o["reviewer_passed"] else ["the reviewer did not pass the objective"])
        d = details_for(call_id, row, companies[call_id])
        prompts[call_id] = assemble(template, o["objective"], row, d)
        why += details_problems(prompts[call_id], d, row)
        if why:
            bad[call_id] = why
        case = {"call_id": int(call_id), "objective": o["objective"], "name": f"{row.first_name} {row.last_name}",
                "company": d["company"] if d["shares"] else None, "email": d["email"] if d["shares"] else None,
                "books_a_meeting": d["books"], "time_style": d["time_style"], "time_zone": d["time_zone"] if d["books"] else None}
        cases.append(case)
    return cases, prompts, bad


def main():
    cases, prompts, bad = build()
    if "--show" in sys.argv:
        print(prompts[int(sys.argv[sys.argv.index("--show") + 1])])
        return
    for call_id, why in bad.items():
        print("PROBLEM call", call_id, why)
    if bad:
        sys.exit(f"{len(bad)} case(s) failed, nothing written")
    with open(DESIGN / "cases.jsonl", "w", encoding="utf-8") as f:
        f.writelines(json.dumps(c) + "\n" for c in cases)
    print(f"wrote {len(cases)} cases; {sum(c['company'] is None for c in cases)} callers withhold their company and email")


if __name__ == "__main__":
    main()
