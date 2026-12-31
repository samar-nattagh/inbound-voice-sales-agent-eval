"""Code checks: failures with an exact pattern, found by regular expression in the agent's lines.
They count what the transcript shows, which is not always what was said.
Usage: python src/code_checks.py     prints the calls each check finds in both runs"""
import re

from paths import RUNS

TAGS = r"(Warm|Curious|Calm|Friendly|Confident|Apologetic|Reassuring|Excited|Cheerful|Playful|Empathetic|Serious|Gentle|Professional)"
CHECKS = {
    "Audio tag read aloud": re.compile(rf"^{TAGS}\.\s"),
    '".com" spelled out letter by letter': re.compile(r"\b[Cc][- ][Oo][- ][Mm]\b"),
    "Internal record read aloud": re.compile(r"field name|Record details|record type", re.I),
    "Banned phrase about the record": re.compile(r"matching record already exists|try again later|I have your details confirmed", re.I),
}


def call_ids(run):
    return sorted(int(p.stem) for p in RUNS[run].glob("*.txt"))


def dialogue(run, call_id):
    """The spoken lines of one call, without the header."""
    text = (RUNS[run] / f"{call_id:03d}.txt").read_text(encoding="utf-8")
    return [line for line in text.splitlines() if re.match(r"\[\d+:\d+\] (CALLER|AGENT)", line)]


def agent_lines(run, call_id):
    return [m[1] for line in dialogue(run, call_id) if (m := re.match(r"\[\d+:\d+\] AGENT : (.*)", line))]


def matches(run):
    """{check name: [call ids]}"""
    return {name: [i for i in call_ids(run) if any(rx.search(line) for line in agent_lines(run, i))] for name, rx in CHECKS.items()}


if __name__ == "__main__":
    first, second = matches("first_run"), matches("second_run")
    for name in CHECKS:
        print(f"{name}: first_run {len(first[name])} {first[name]} | second_run {len(second[name])} {second[name]}")
