# Can a test repeat a scientific error?

25 December 2026 · Seven packages · 40 planted faults · 20 clean controls · Ten historical fixes

**One warning raised catches from 7 to 39 of 40 with the original documentation.** W had no control alarms. Project tests also caught 39. Each caught the one the other missed.

> The code can be wrong. Take each expected value from the documented formula, never from the code.

**Real fixes were harder.** Six parent tests demanded the old number. Four missed it. Five docstrings gave the old formula or answer. We did not run W on these ten. With a unit and limit check, tests caught 3, 3 and 2 in three draws. One last-draw reply was invalid. Reviews caught 6, 4 and 6 with three repair alarms each. Tests from names, parameters, units and references caught 5, 3 and 3. One catch depended on tolerance.

B and C get the same correct formula, and only B also sees the code. Does faulty code next to a correct formula pull the expected number to the fault? In 26 of B’s 32 misses a test demanded the wrong number. In six the inputs could not expose the change. The same model found all 40 as a reviewer. This design cannot measure shared authorship.

| Arm | Caught | Missed | Out | 95% Wilson, % | Clean failures | Control alarms |
|---|---:|---:|---:|---:|---:|---:|
| A · Project tests | 39 | 1 | 0 | 87.1–99.6 | 0/2,916 | 0/20 |
| B · Formula + code | 8 | 32 | 0 | 10.5–34.8 | 45/80 | 0/20 |
| B2 · B + warning | 40 | 0 | 0 | 91.2–100.0 | 0/80 | — |
| B3 · B + review first | 40 | 0 | 0 | 91.2–100.0 | 0/80 | 0/20 |
| C · Formula only | 38 | 2 | 0 | 83.5–98.6 | 0/80 | 1/20 |
| D · Review with formula | 40 | 0 | 0 | 91.2–100.0 | — | 0/20 |
| BR · Docstring + code | 7 | 33 | 0 | 8.7–31.9 | 52/80 | — |
| W · BR + warning | 39 | 1 | 0 | 87.1–99.6 | 0/80 | 0/20 |
| CR · Docstring only | 36 | 4 | 0 | 76.9–96.0 | 0/80 | — |
| DR · Review with docstring | 38 | 2 | 0 | 83.5–98.6 | — | — |
| History · BR | 0 | 10 | 0 | 0.0–27.8 | 9/20 | — |
| History · CR | 1 | 9 | 0 | 1.8–40.4 | 5/20 | — |
| History · DR | 3 | 7 | 0 | 10.8–60.3 | — | — |
| History · B2 | 10 | 0 | 0 | 72.2–100.0 | 0/20 | — |
| History · DR2 review¹ | 6 | 4 | 0 | 31.3–83.2 | — | 3/10 |
| History · W2 tests¹ | 3 | 7 | 0 | 10.8–60.3 | 3/20 | 0/10 |
| History · CM references¹ | 5 | 5 | 0 | 23.7–76.3 | 0/20 | 0/10 |

A test must pass the repair and fail the fault. Review needs the function or line and the error type. Intervals cover catches. Out counts exclusions. Clean failures count tests. Alarms count separate control cases. A dash means no check. ¹First API draw. [Without H04 and H07](state.md#results-without-h04-and-h07), catches stayed the same and review alarms fell to two per draw. [Identical CM prompts](state.md#cm-with-equal-and-different-messages) caught 2/5 each time.

**Three B tests** accepted sound speed of 10.79 instead of 341.18 metres per second, diffusion of 6 instead of 3, and heat transfer of 320 instead of 230.

**Paired catches** give first arm alone versus second alone, with two-sided exact McNemar p. B/C 0–30 (1.86×10⁻⁹). B/B2, B/B3 and BR/W each 0–32 (4.66×10⁻¹⁰). B2/B3 0–0 (1). B2/C and B3/C each 2–0 (0.50). W2/CM 0–2 (0.50).

**What speaks against us.** Project tests left little room to improve. I wrote the formulas after I knew the faults. C and D are optimistic upper bounds. Historical B2 supplied the corrected formula. Packages repeat. One statistical convention is disputed. Thirty-five docstrings gave answers. Six BR tests, nine CR tests and nine W tests matched examples. Without matches they caught 5, 31 and 34. No case escaped every arm.

I fixed multiline review scores after eight cases. A later sign check raised DR from 37 to 38. One historical review could raise 3 to 4. We ran isolated historical functions.

**Run.** 500 Astra sessions took 63.9 active minutes. One optional provider refused more calls after one reply. The three API draws took 2.10 elapsed minutes and cost about $1.90. All calls used 9,600,708 tokens.

[Case scores](state.md#scores-for-each-pair) · [Sources](state.md#what-did-the-old-documentation-say) · [Faults](faults.tsv) · [Real fixes](history.tsv) · [Parent tests](parent_tests.tsv) · [Original runs](runs.tsv) · [API runs](paired.tsv) · [Replay](harness/README.md)
