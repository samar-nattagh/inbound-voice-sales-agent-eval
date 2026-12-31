# Results

The first run is 100 simulated calls to the agent before the fixes. The second run is 100 new simulated calls to the live agent after the fixes, with the same 100 callers and goals. I listened to and labeled the first run. The second run has no human labels, so its numbers are what the judges and code checks found.

## Judges

Calls each judge failed, out of 100:

| Failure type | My labels, first run | Judge, first run | Judge, second run | Change |
|---|---|---|---|---|
| Pushing a meeting | 30 | 31 | 10 | -21 points |
| Acknowledgment | 22 | 22 | 5 | -17 points |

## Code checks

Code checks on all 100 calls in each run:

| Check | First run | Second run |
|---|---|---|
| Audio tag read aloud | 1 | 0 |
| ".com" spelled out letter by letter | 27 | 10 |
| Internal record read aloud | 3 | 0 |
| Banned phrase about the record | 1 | 0 |

## Judge mistakes

The judges' counts include their mistakes. In the first run, the judge for pushing meetings failed two calls I hadn't labeled with that failure (17 and 436) and passed one I had (213). The acknowledgment judge failed two I hadn't labeled (97 and 452) and passed two I had (266 and 300).

In 3 of the 10 second-run calls that the judge for pushing meetings failed (16, 140 and 398), its reason was a sales follow-up or a request for contact details, not a meeting offer.

## What is still open

Not everything is fixed. The agent still spelled out ".com" in 10 calls when it read an email address back. One caller who asked for a rep still got a pitch first (call 103), and one researcher was still offered a meeting after saying no (call 211).
