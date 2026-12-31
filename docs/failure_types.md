# Failure types

I listened to each call and wrote notes with no categories fixed in advance. Then I grouped notes that describe the same behavior, with help from Claude. Labels were checked against written rules with Claude's help, and I made the final call on each one. A call can appear in more than one group. The call ids are in [failure_labels.csv](../data/annotations/failure_labels.csv) and the notes are in [call_notes.csv](../data/annotations/call_notes.csv).

## Counted across all 100 calls

| Failure type | Calls | What happens | Example |
|---|---|---|---|
| Pushing a meeting | 30 | The caller says they want to learn more, only want information, or aren't ready to book, and the agent offers a meeting anyway. Once is enough. | Call 299: the caller says "Not just yet" and gets the same offer again. |
| Not acknowledging the caller | 22 | The agent offers times that don't fit, without saying so. Either the caller asked for a time that isn't available, or the times are strange for the caller's time zone. | Call 350: the caller asks for mornings and is offered afternoons, with no mention of the mismatch. |
| Wrong routing | 8 | The agent takes the wrong path for the request. | Call 257: the caller asks for a sales rep and gets a product pitch. |

### What counts as not acknowledging the caller

A call has this failure if either of these happens:

- **The requested time isn't available.** The caller asks for a day, time or time of day, and the agent offers something else without saying so.
- **The times are strange for the caller's time zone.** The agent offers times outside business hours without saying they're unusual. I counted start times from 9 a.m. to 5 p.m. as business hours. This doesn't apply if the caller asked for those hours.

Call 121 is an example of the second: the caller is in Singapore and is offered 3, 3:30 and 4 a.m.

## Counted in calls 1 to 50 only

These groups were not counted in calls 51 to 100, so there is no figure for all 100 calls. The notes on the later calls do mention some of them.

| Failure type | Calls | What happens | Example |
|---|---|---|---|
| Email spell-back | 8 | The agent skips the spell-back, overdoes it, or does not repeat it after a correction. | Call 473: it gets stuck misspelling the email. |
| Robotic wording | 5 | Questions sound scripted. | Call 147: "What would you like clarified?" |
| Booked time not confirmed | 4 | The call ends without the meeting time being repeated. | Call 167. |
| Record errors | 4 | The agent mishandles the caller's details. | Call 4: it reads an internal record aloud. |
| Speech artifacts | 3 | The agent says or mispronounces something a person would not. | Call 441: it reads audio tags aloud. |
| Slot unavailable, no retry | 2 | When a time is gone, the agent does not look for another. | Calls 214 and 496. |

## Left out on purpose

- **Asking the caller to confirm their name.** Some notes mention it, but hard names need it, so it is not a failure.
- **Loops and cut-off speech.** These looked like problems with the calling platform.
- **Mistakes by the simulated caller.** The notes say so when I noticed one.
