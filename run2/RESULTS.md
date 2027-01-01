# Second run: other GPT models (1 January 2027)

## Answer
The main result is not an accident of GPT-6.3 Astra. With the formula in the prompt it holds on 3 of 4 other models.
With only the package documentation it is not general by the sealed rule: 2 of 4 hold clearly.
`gpt-4.1` does not hold there, and `gpt-5.2` is on the line.

## Verdicts by the sealed rule (PLAN.md)
| Model | Formula setting (B, C, B2) | Documentation setting (BR, CR, W) |
|---|---|---|
| gpt-6.3-astra (anchor, plain API) | HOLDS | HOLDS |
| gpt-6.2-sol | HOLDS | HOLDS |
| gpt-6-luna | HOLDS | HOLDS |
| gpt-5.2 | HOLDS | WEAKER in draw 1 (warning: 4 false alarms against 1), HOLDS in draw 2 (3 against 2) |
| gpt-4.1 | WEAKER (warning gains 8, twice) | DOES NOT HOLD (warning gains 6, then 4) |

## What does not hold
- The warning is not enough for `gpt-4.1`: with the code and the warning it catches 12 and 11 of 40 (pilot: 40).
- With only the documentation, the warning can add false alarms: `gpt-5.2` 4 of 20 (draw 2: 3), `gpt-4.1` 6 of 17.
- "With the corrected formula and the warning, 10 of 10 real fixes" does not repeat: Astra 7, Sol 9, 5.2 5, Luna 6 of 9, 4.1 2 of 6.
  Astra's three misses are honest: its tests never reach the faulty input. The pilot number was one draw in another client.
- `gpt-4.1` often writes an answer that cannot be read (76 of 390, draw 1). These are INVALID, not misses.
  Counting them as misses instead changes no verdict.

## What holds everywhere
- Tests written with the faulty code in view catch few faults on every model: 1 to 6 of 40 (formula), 4 to 14 (documentation).
- Without the code, reasoning models catch 27 to 38 of 40.
- Real fixes with old documentation stay near zero (0 or 1), with or without code.

## Limits
One vendor. One draw, plus a second where the plan asked for it. The same 40 planted faults, short functions.
The pilot used the Codex client; this run uses the plain Responses API, so the numbers of the anchor differ (B 1, pilot 8).
The false alarms of B2, BR and CR have no pilot value; their control prompts come from the pilot's own generator.

## Method facts
2,704 calls, 13.91 dollars at list prices (no invoice checked). 4 `gpt-5.2` answers were cut at 8,000 tokens;
they were sent again with 32,000 and came back complete. Effort medium, none for `gpt-4.1`.
More than 40 raw answers read by hand. Scorer unchanged; on the pilot's saved answers it gives 8, 38, 40, 7, 36, 39.
No model code was executed. Plan and prompts were sealed before the first paid call (seal.sha256).
Repeat the score: `sh repeat.sh` in the folder above; it runs `run2/repeat.py`.

## Table
Caught and alarms count valid replies; the number of valid ones is in brackets.

| Model | Draw | Arm | Caught of 40 (valid) | False alarms of 20 (valid) | Real fixes | Invalid | Cost $ |
|---|---:|---|---:|---:|---:|---:|---:|
| gpt-6.3-astra | 1 | B | 1 (40) | 0 (20) | - | 0 | 0.382 |
| gpt-6.3-astra | 1 | B2 | 40 (40) | 0 (20) | 7 (10) | 0 | 0.475 |
| gpt-6.3-astra | 1 | C | 37 (40) | 0 (20) | - | 0 | 0.334 |
| gpt-6.3-astra | 1 | BR | 4 (40) | 0 (20) | 0 (10) | 0 | 0.655 |
| gpt-6.3-astra | 1 | W | 38 (40) | 0 (20) | - | 0 | 0.544 |
| gpt-6.3-astra | 1 | CR | 36 (40) | 0 (20) | 1 (10) | 0 | 0.580 |
| gpt-6.2-sol | 1 | B | 3 (40) | 0 (20) | - | 0 | 0.122 |
| gpt-6.2-sol | 1 | B2 | 40 (40) | 0 (20) | 9 (10) | 0 | 0.136 |
| gpt-6.2-sol | 1 | C | 37 (40) | 0 (20) | - | 0 | 0.084 |
| gpt-6.2-sol | 1 | BR | 5 (40) | 0 (20) | 0 (10) | 0 | 0.193 |
| gpt-6.2-sol | 1 | W | 38 (40) | 0 (20) | - | 0 | 0.158 |
| gpt-6.2-sol | 1 | CR | 38 (39) | 0 (20) | 1 (10) | 1 | 0.181 |
| gpt-5.2 | 1 | B | 2 (40) | 0 (20) | - | 0 | 0.665 |
| gpt-5.2 | 1 | B2 | 34 (39) | 0 (19) | 5 (10) | 2 | 1.050 |
| gpt-5.2 | 1 | C | 34 (40) | 0 (20) | - | 0 | 0.842 |
| gpt-5.2 | 1 | BR | 5 (40) | 1 (20) | 0 (10) | 0 | 1.197 |
| gpt-5.2 | 1 | W | 31 (39) | 4 (20) | - | 1 | 1.012 |
| gpt-5.2 | 1 | CR | 29 (39) | 2 (20) | 0 (10) | 1 | 1.269 |
| gpt-5.2 | 2 | BR | 6 (38) | 2 (20) | 0 (10) | 2 | 1.158 |
| gpt-5.2 | 2 | W | 29 (40) | 3 (19) | - | 1 | 0.890 |
| gpt-6-luna | 1 | B | 6 (38) | 0 (19) | - | 3 | 0.016 |
| gpt-6-luna | 1 | B2 | 32 (39) | 1 (19) | 6 (9) | 3 | 0.017 |
| gpt-6-luna | 1 | C | 31 (38) | 0 (20) | - | 2 | 0.012 |
| gpt-6-luna | 1 | BR | 8 (39) | 1 (20) | 0 (9) | 2 | 0.023 |
| gpt-6-luna | 1 | W | 31 (38) | 0 (19) | - | 3 | 0.020 |
| gpt-6-luna | 1 | CR | 27 (39) | 3 (19) | 1 (10) | 2 | 0.024 |
| gpt-6-luna | 2 | BR | 9 (38) | 2 (20) | 0 (9) | 3 | 0.021 |
| gpt-6-luna | 2 | CR | 28 (36) | 2 (20) | 0 (9) | 5 | 0.028 |
| gpt-4.1 | 1 | B | 4 (32) | 4 (16) | - | 12 | 0.097 |
| gpt-4.1 | 1 | B2 | 12 (36) | 3 (17) | 2 (6) | 11 | 0.122 |
| gpt-4.1 | 1 | C | 24 (30) | 4 (16) | - | 14 | 0.076 |
| gpt-4.1 | 1 | BR | 12 (33) | 5 (16) | 0 (5) | 16 | 0.158 |
| gpt-4.1 | 1 | W | 18 (32) | 6 (17) | - | 11 | 0.148 |
| gpt-4.1 | 1 | CR | 25 (33) | 4 (18) | 0 (7) | 12 | 0.135 |
| gpt-4.1 | 2 | B | 3 (32) | 4 (16) | - | 12 | 0.097 |
| gpt-4.1 | 2 | B2 | 11 (33) | 3 (16) | 2 (6) | 15 | 0.123 |
| gpt-4.1 | 2 | C | 24 (33) | 5 (18) | - | 9 | 0.070 |
| gpt-4.1 | 2 | BR | 14 (34) | 4 (16) | 0 (5) | 15 | 0.163 |
| gpt-4.1 | 2 | W | 18 (29) | 6 (17) | - | 14 | 0.153 |
| gpt-4.1 | 2 | CR | 24 (33) | 2 (17) | 1 (6) | 14 | 0.141 |
