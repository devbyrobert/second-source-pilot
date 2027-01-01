# Second run: does the main result hold on other GPT models?

Written 2027-01-01T06:08Z, before the first paid call.

## Models and prices (dollars per million tokens)
Source: https://developers.openai.com/api/docs/pricing, standard tier, read 1 January 2027.

| Model | Why | Input | Cached | Write | Output | Effort |
|---|---|---:|---:|---:|---:|---|
| gpt-6.3-astra | anchor: the pilot model, now over the plain API | 8 | 0.40 | 10 | 40 | medium |
| gpt-6.2-sol | newest mid-size | 2 | 0.10 | 2.5 | 10 | medium |
| gpt-6-luna | smallest | 0.10 | 0.01 | 0.125 | 0.50 | medium |
| gpt-5.2 | older generation with reasoning | 1.75 | 0.175 | 1.75 | 14 | medium |
| gpt-4.1 | oldest, no reasoning, deprecated | 2 | 0.50 | 2 | 8 | none |

## Arms and cases (prompts.jsonl, 390 calls per model)
Formula setting: B (code), C (no code), B2 (code + warning).
Documentation setting: BR (code), CR (no code), W (code + warning).
Each arm: 40 faults F01-F40 and 20 clean controls C01-C20. Ten real fixes H01-H10 in BR, CR, B2.
One draw, one fresh message per call, no system prompt, no tools.
Saved prompts are unchanged. The controls of B2, BR and CR did not exist; the pilot's own generator
(extend.question) builds them, and it reproduces every saved fault and control prompt byte for byte.
The two settings keep their own warning text, as in the pilot. Review arms D and DR are not repeated.

## Scorer
Unchanged: added.scored for B2, BR, CR, W and H; score.assess for B and C (as in score_api.py).
A cut or unreadable answer is INVALID, not a miss. Model code is never executed.

## What decides (per model and per setting, caught of the valid faults)
HOLDS: without code minus with code >= 15 of 40, and code+warning minus code >= 15,
both with exact McNemar p < 0.05, and neither better arm has more than 2 control alarms of 20 above the code arm.
DOES NOT HOLD: one of the two gaps is below 8 or reversed, or an arm's gain costs 5 or more extra control alarms.
Between these: WEAKER.
General for GPT models only if at least 3 of the 4 non-anchor models HOLD in the formula setting and at
least 3 of 4 in the documentation setting. Otherwise it is a result of some models.
If the anchor does not hold over the API, the pilot result depended on the Codex client.

## Extra draws
Only for a model and arm pair whose gap is between 8 and 20 faults, or flips a verdict.

## Money
Runner option --dollars on every run. All runs together at most 60 dollars.

## Limits known now
The pilot used the Codex client with its own instructions; this run does not. One vendor only.
The smoke run (F01, F02, C01) checks the format; its answers stay out of the table, the full run asks again.
