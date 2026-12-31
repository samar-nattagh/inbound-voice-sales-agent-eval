# How each issue was handled

I sorted the issues into four groups: prompt fixes, routing and state tracking fixes, code checks, and LLM judges. The first two change the agent. The last two find failures in new calls. Some issues are in more than one group.

This is a plain summary. The agent's own prompt is not in this repo. It does not list every change.

## Prompt fixes

Changes to the agent's instructions.

| Issue | Change |
|---|---|
| Pushing a meeting | Do not repeat the meeting offer word for word. Stop offering after a "no", a "not yet" or "just researching". Offer to follow up at the first question the agent cannot answer. |
| Not acknowledging the caller | Respond to what the caller just said before moving on. Say so when the times on offer do not match the request. Ask for the time zone first, and apologize for early or late times and offer to look again. Never give times in UTC. Do not repeat the same acknowledgment or thank the caller every turn. |
| Email spell-back | Read the email back every time and wait for a yes. |
| Name spell-back | Say the full name, spell it, and wait for a yes. |
| Robotic wording | Use everyday words when something goes wrong. Ask specific questions. Reassure the caller before asking what to clarify. |
| Booked time not confirmed | Repeat the day, time and time zone after booking. |
| Record errors | Do not say details are saved until they are. If the caller is already in the system, say that in plain words. |
| Speech artifacts | Say ".com" as a word. |

## Routing and state tracking fixes

Routing decides which part of the agent handles the caller. State is what the agent keeps track of during a call, such as whether a meeting is booked.

| Issue | Change |
|---|---|
| A caller who asks for a sales rep or a meeting gets a product pitch | Send them straight to giving their details. |
| A caller who only wants a follow-up is sent to scheduling | Record that they want a follow-up only, and skip scheduling. |
| The agent keeps offering a meeting after the caller chose a follow-up instead | Check for that choice before offering a meeting. A plain "no" is not recorded, so the prompt fix above covers it. |
| A caller who has booked a meeting asks for materials and is offered another meeting | Check whether a meeting is booked. If it is, offer to have the materials emailed. |
| The agent asks for details it already has | Check whether the details are saved before asking. |
| A record is created before the email is confirmed | Block saving until the caller confirms the email. |
| A time is no longer available and the agent doesn't look for another | Look for other times, and count failed bookings so it tries up to 3 times before handing off. |

## Code checks

Issues with an exact pattern. The code is in [code_checks.py](../src/code_checks.py).

| Check | What it looks for |
|---|---|
| Audio tag read aloud | A tone label such as "Warm" or "Calm" spoken at the start of a line |
| ".com" spelled out letter by letter | "C-O-M" in the agent's lines |
| Internal record read aloud | Field labels from the sales record |
| Banned phrase about the record | Set phrases such as "matching record already exists" |

An internal record read aloud has a check but no fix of its own. It came up in the notes for one call, so I held off on changing the agent.

## LLM judges

Issues that depend on what the caller said earlier, so a pattern can't find them. See [judges.md](judges.md).

- **Pushing a meeting**
- **Not acknowledging the caller**

## What the second run can show

The fixes were made together and tested together in the second run, so no single change can be credited. The ".com" fix worked only in part: the agent still spelled it out in 10 of 100 calls, always while reading an email address back.
