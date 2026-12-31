# Simulation design

Each of the 100 calls combines a value from five dimensions into a tuple, such as a caller with a hard name who wants to schedule a meeting. I gave slightly more weight to scenarios that are harder to handle, such as harder names, times outside business hours, and time zones outside the US. The calls are stratified by intent and name difficulty, and balanced on the other three. No language model took part in this step.

| Dimension | Value | Weight |
|---|---|---|
| Intent | Schedule meeting | 45% |
|  | Research only | 30% |
|  | Talk to sales immediately | 25% |
| Name difficulty | Easy (one obvious spelling) | 25% |
|  | Medium (mixed-origin, some ambiguous letters) | 40% |
|  | Hard (long or unusual, needs spelling out and correcting) | 35% |
| Industry | Financial services | 20% |
|  | Healthcare | 20% |
|  | Media streaming | 20% |
|  | Manufacturing | 20% |
|  | Higher education | 20% |
| Product | Servers | 20% |
|  | SummitLink Router | 20% |
|  | Preventive maintenance plan | 20% |
|  | Priority Care program | 20% |
|  | Guided Installation | 20% |
| Time preference* | Next available slot (no preference) | 10% |
|  | Rough window, asks what's open | 20% |
|  | Specific day and time | 20% |
|  | Outside business hours | 25% |
|  | Time zone outside the US (e.g. Central European) | 25% |

*Only for calls where the caller wants a meeting or sales rep. That is 70 of the 100.

The weights are in [dimensions_and_weights.csv](../data/simulation_design/dimensions_and_weights.csv) and the 100 combinations are in [tuples.csv](../data/simulation_design/tuples.csv). Call numbers are labels, so they are not consecutive and some are above 100.

A language model then wrote a goal for each caller, and code and a second language model checked each one. A call simulator phoned the agent and played each caller. Calls stop at 15 agent turns.
