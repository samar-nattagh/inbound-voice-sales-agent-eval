# Limitations

## The second run

The second run is 100 new simulated calls to the live agent after the fixes, with the same 100 callers and goals as the first run.

- **It has no human labels.** The changes are in what the judges and code checks found. The judges miss failures and raise false alarms, so a drop in the calls they fail is not the same as a drop in real failures.
- **Each caller called once per run.** Two calls with the same goal can go differently by chance, so a change in one call says little. Look at the totals.
- **All the fixes were in place at once.** The totals cannot show which fix made a difference.
- **Only two failure types have a judge.** For most of the others there is no second-run result.

## Labels

- **One person labeled the calls.** Labels were checked against written rules with Claude's help, and I made the final call on each one. Nobody else labeled them, so there is no measure of agreement.
- **The test is not fully independent.** The rules were written after listening to all 100 calls, so the test scores may be a little high.
- **The judge is also Claude.** Some of its agreement with the labels could come from that.
- **Some calls were close.** For pushing, I didn't count calls 175 and 436, where the caller went on to book or agree to a meeting. For acknowledgment, I didn't count calls where at least one of the times fit the request, where the caller had asked for an evening, or where the time zone wasn't clear.

## The judge for pushing meetings is stricter than my labels

I counted meeting offers. The judge's prompt also counts other sales steps, such as offering a follow-up or asking for contact details. In the second run, 3 of the 10 calls it failed (16, 140 and 398) were for that, not for a meeting offer.

## The acknowledgment judge is looser about hours than my labels

My labels fail a call if one offered time is outside 9 a.m. to 5 p.m. for the caller. The judge fails a call only when nearly all the offered times are inconvenient, and it treats times before 8 a.m. or from about 5:30 p.m. that way. That is why it missed calls 266 and 300.

## The judge prompts were drafted from calls 1 to 50

Claude drafted the acknowledgment prompt from my notes, my labels and the transcripts. Only 3 of the 10 failing calls in calls 1 to 50 have a note about this problem in the version it read, so it worked out the rest from the labels and transcripts. The draft also used the development calls, so the scores on those may be a little high.

## Few failing acknowledgment calls

There are 10 failing calls in calls 1 to 50 and 12 in calls 51 to 100. One call moves the rate on calls 51 to 100 by about 8 points.

## Calls stop at 15 agent turns

70 of 100 calls in the first run and 51 of 100 in the second reached the limit. Many ended before booking or saving details, so those steps are under-tested. I did not use "meeting booked" as a measure for this reason.

## Transcripts are not the audio

I took notes from the audio. The judges and code checks read transcripts, which contain errors and sometimes put lines out of order, mostly in the first turns. Some misses and false alarms may be transcript errors.

## One simulated voice

Every caller used the same calm voice and manner. Calls differ in what the caller wants, not in how they sound. Some odd moments came from the simulated caller.

## Callers talked over the agent and went silent

These counts are for the first run. They come from the calling platform's audio timing, which is not in this repo.

- **Talking over:** both sides spoke at once in 42 of 100 calls, 71 times in all, usually for about half a second. The count does not say who started.
- **Silence:** in 27 of 100 calls, the caller took 8 seconds or more to speak after the agent stopped. Some of these may be waits while the agent looked something up. The agent asked "Are you still there?" in 21 calls in each run.

In the transcripts, "(cut off)" marks a caller line that was interrupted before it finished. It appears in 63 calls in the first run and 70 in the second. The log could not mark this for the agent, so the agent's lines never show it.

## Callers followed the examples in their prompt

The caller prompt had three example calls and told the caller not to copy them. Callers rarely reused the wording, but 15 of the 30 research-only callers asked for a case study in the first run, and no caller's goal mentions one. Two of the three examples ask for a case study, so the examples are a likely cause. That is not proven, because the prompt also lists case studies as something the agent can talk about.
