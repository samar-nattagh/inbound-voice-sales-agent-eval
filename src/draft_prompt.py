"""Draft the starting prompt for the acknowledgment judge from my notes. The request holds my notes, the labels for this failure and the
transcripts for calls 1 to 50. Needs requirements-judges.txt and the Claude command line, signed in.

Usage: python src/draft_prompt.py          Writes judges/results/new_draft_acknowledgment.txt"""
from judge_model import ClaudeCLI, transcript
from metrics import JUDGED, labels, notes_for_prompts, split
from paths import JUDGES

SYSTEM = ("You write prompts for an LLM judge. The judge reads one phone-call transcript between a sales-assistant AI agent (AGENT) and a "
          "caller (CALLER) and gives a verdict of fail or pass for one kind of failure.")
TASK = ("Below are 50 calls. Each has the transcript, the annotator's note and whether the annotator marked it with one kind of failure, which they call "
        '"Not acknowledging the caller". The notes are in the annotator\'s own words. They cover many kinds of problem, so some notes are about '
        "other things, and some calls have no note. The annotator only marked failures and never marked a call as good. A call that is not marked "
        "with this failure is only assumed to be a pass, so do not treat it as one the annotator checked and approved for this.\n\n"
        "Write the judge prompt for this failure. Work out what the annotator means by it from their notes, together with the labels and transcripts. "
        "The judge must also work on calls you have not seen. It sees only the transcript, not the note or the label.\n\n"
        "End the prompt with these lines:\nOutput exactly:\nReason: <one to three sentences quoting the deciding line(s)>\nVerdict: fail or pass\n\n"
        "Reply with the prompt only.")


def main():
    failing, notes, parts = labels(JUDGED["acknowledgment"]), notes_for_prompts(), split()
    building = set(parts["train"] + parts["dev"])
    calls = [f"=== Call {i} ===\n{'Marked with this failure' if i in failing else 'Not marked with this failure (assumed pass)'}\n"
             f"Note: {notes[i]}\nTranscript:\n{transcript('first_run', i)}" for i in notes.index if i in building]
    draft = ClaudeCLI().ask(SYSTEM, TASK + "\n\n" + "\n\n".join(calls))
    (JUDGES / "results/new_draft_acknowledgment.txt").write_text(draft.strip() + "\n", encoding="utf-8")
    print("saved new_draft_acknowledgment.txt")


if __name__ == "__main__":
    main()
