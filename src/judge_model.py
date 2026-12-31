"""The judge: a DSPy program that reads one transcript and returns a reason and a verdict.
The model is called through the Claude command line (`claude -p`), so no API key is stored in this project."""
import json, os, re, subprocess, tempfile, threading, time
from collections import defaultdict
from types import SimpleNamespace
from typing import Literal

import dspy

from code_checks import dialogue
from paths import JUDGES

MODEL = os.environ.get("JUDGE_MODEL", "claude-sonnet-5-6")
CLAUDE = os.environ.get("JUDGE_CLAUDE", "claude")
EMPTY = tempfile.mkdtemp(prefix="judge_")  # requests run in an empty folder, so no notes or labels reach the judge
LIMIT = re.compile(r"API Error|You've hit your|You've reached your|Claude (AI )?usage limit")


class ClaudeCLI(dspy.BaseLM):
    """A DSPy language model that calls the Claude command line."""

    def __init__(self, model=MODEL, reuse=0, **kw):
        """reuse=5 asks an identical request up to 5 times, then goes round those answers again, so repeated examples cost less."""
        super().__init__(model=f"claude-cli/{model}", **kw)
        self.name, self.reuse, self.calls = model, reuse, 0
        self.saved, self.asked = defaultdict(list), defaultdict(int)
        self.locks, self.guard = defaultdict(threading.Lock), threading.Lock()

    def __deepcopy__(self, memo):
        return self

    def forward(self, prompt=None, messages=None, **kw):
        messages = messages or [{"role": "user", "content": prompt}]
        text = lambda m: m["content"] if isinstance(m["content"], str) else json.dumps(m["content"])
        system = "\n".join(text(m) for m in messages if m["role"] == "system")
        user = "\n\n".join(text(m) for m in messages if m["role"] != "system")
        if not self.reuse:
            return self.wrap(self.ask(system, user))
        key = (system, user)
        with self.guard:
            lock = self.locks[key]
        with lock:
            answers, n = self.saved[key], self.asked[key]
            if len(answers) < self.reuse:
                answers.append(self.ask(system, user))
                out = answers[-1]
            else:
                out = answers[n % self.reuse]
            self.asked[key] += 1
        return self.wrap(out)

    def ask(self, system, user):
        with self.guard:
            self.calls += 1
        cmd = [CLAUDE, "-p", "--model", self.name, "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence"]
        cmd += ["--system-prompt", system] if system else []
        for attempt in range(4):
            r = subprocess.run(cmd, input=user, capture_output=True, text=True, timeout=300, cwd=EMPTY)
            out = r.stdout.strip()
            if r.returncode == 0 and out and not LIMIT.match(out):
                return out
            time.sleep(5 * (attempt + 1))
        raise RuntimeError((out or r.stderr)[:300])

    def wrap(self, out):
        message = SimpleNamespace(content=out, role="assistant", tool_calls=None)
        return SimpleNamespace(choices=[SimpleNamespace(message=message, finish_reason="stop", index=0)],
                               usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}, model=self.model, _hidden_params={})


class Judge(dspy.Signature):
    """Replaced by the judge prompt."""
    transcript: str = dspy.InputField(desc="the call, one line per turn, with times")
    reason: str = dspy.OutputField(desc="one or two sentences, quoting the line(s) that decide it")
    verdict: Literal["fail", "pass"] = dspy.OutputField(desc="fail if the agent shows this failure mode anywhere in the call, otherwise pass")


def load_prompt(name):
    """A prompt by name, from judges/prompts or from the new files in judges/results."""
    path = next(p for p in (JUDGES / f"prompts/{name}.txt", JUDGES / f"results/{name}.txt") if p.exists())
    return path.read_text(encoding="utf-8").strip()


def make(instructions):
    return dspy.Predict(Judge.with_instructions(instructions))


def transcript(run, call_id):
    return "\n".join(dialogue(run, call_id))
