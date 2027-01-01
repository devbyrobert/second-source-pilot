# Can a test repeat a scientific error?

A pilot of one day (25 December 2026). AI agents built it. The author is Robert Mukhametov.

## Repeat the score

```sh
sh repeat.sh
```

It needs `uv` or Python 3.12. It downloads the pinned packages from PyPI once. After that it runs offline. It calls no model, needs no key and costs nothing. It scores every saved answer again and compares the result with the saved ledger. One `INVALID` line is expected from the first run: one reply in the third paired draw is not complete. The last line of the second run counts its own unreadable answers.

It does not run the projects' own tests again. It reads the saved records of those runs.

## Planted faults: 40 faults, 20 clean controls, one model (GPT-6.3 Astra)

| Who checks | Right formula in the prompt | Only the package's documentation |
|---|---:|---:|
| AI writes tests and sees the code | 8 | 7 |
| AI writes tests and does not see the code | 38 | 36 |
| AI reviews the code | 40 | 38 |
| AI writes tests, sees the code, reads one warning | 40 | 39 |

The projects' own tests caught 39 of the 40.

## Ten real fixes

| Check | Caught of 10 |
|---|---|
| Tests, code and old documentation | 0 |
| Tests, old documentation only | 1 |
| Review, old documentation | 3 |
| Tests, repaired formula and the warning (upper limit) | 10 |
| Review with a unit and limit check, three runs | 6, 4, 6 (alarms on 3 repaired versions each time) |
| Tests with the same request, three runs | 3, 3, 2 |
| Tests from name, units and references only, three runs | 5, 3, 3 |

## Second run

The pilot was one day and one model. On 1 January 2027 we ran it again on five GPT models: gpt-6.3-astra (the pilot model), gpt-6.2-sol, gpt-5.2, gpt-6-luna and gpt-4.1. The saved prompts and the scorer are the same. Three of the setups had no clean control prompts in the pilot, so the pilot's own generator built them. The client is different: the pilot used Codex, this run used the plain Responses API. The plan and prompts were sealed before the first paid call, but with our own clock.

What was confirmed:

- The main result of the pilot: tests written with the faulty code in view miss most faults. Tests written without the code, or with one warning, catch most of them.
- With the right formula in the prompt, this holds on the pilot model and on 3 of the 4 others. gpt-4.1 is weaker.

What did not repeat:

- With only the package documentation, it holds on the pilot model, but clearly on only 2 of the 4 others. The rule fixed before the run asked for 3, so it is not general.
- The warning fails on gpt-4.1. With code, formula and warning it caught 12 faults in 36 valid answers, and 11 in 33 in a second draw.
- The warning can add false alarms. gpt-5.2 with documentation gave 4 of 20 with the warning and 1 of 20 without it. In a second draw it was 3 of 19 and 2 of 20, so the difference is not stable.
- The 10 of 10 real fixes from the pilot (repaired formula and warning) did not repeat:
  - gpt-6.3-astra: 7 of 10
  - gpt-6.2-sol: 9 of 10
  - gpt-5.2: 5 of 10
  - gpt-6-luna: 6 of 9 valid
  - gpt-4.1: 2 of 6 valid

gpt-4.1 also wrote 76 unreadable answers of 390 in the first draw. They count as invalid, not as misses.

**Right formula in the prompt.** Caught of 40 faults, and false alarms on 20 clean controls.

| Model | Sees the code | Sees the code and one warning | Does not see the code |
|---|---:|---:|---:|
| gpt-6.3-astra (pilot model) | 1 · 0 false | 40 · 0 false | 37 · 0 false |
| gpt-6.2-sol | 3 · 0 false | 40 · 0 false | 37 · 0 false |
| gpt-5.2 | 2 · 0 false | 34 of 39 · 0 of 19 false | 34 · 0 false |
| gpt-6-luna | 6 of 38 · 0 of 19 false | 32 of 39 · 1 of 19 false | 31 of 38 · 0 false |
| gpt-4.1 | 4 of 32 · 4 of 16 false | 12 of 36 · 3 of 17 false | 24 of 30 · 4 of 16 false |

**Only the package's documentation.** Caught of 40 faults, and false alarms on 20 clean controls.

| Model | Sees the code | Sees the code and one warning | Does not see the code |
|---|---:|---:|---:|
| gpt-6.3-astra (pilot model) | 4 · 0 false | 38 · 0 false | 36 · 0 false |
| gpt-6.2-sol | 5 · 0 false | 38 · 0 false | 38 of 39 · 0 false |
| gpt-5.2 | 5 · 1 false | 31 of 39 · 4 false | 29 of 39 · 2 false |
| gpt-6-luna | 8 of 39 · 1 false | 31 of 38 · 0 of 19 false | 27 of 39 · 3 of 19 false |
| gpt-4.1 | 12 of 33 · 5 of 16 false | 18 of 32 · 6 of 17 false | 25 of 33 · 4 of 18 false |

**Ten real fixes.** Tests caught, of 10.

| Model | Code and old documentation | Old documentation only | Code, repaired formula and the warning |
|---|---:|---:|---:|
| gpt-6.3-astra (pilot model) | 0 | 1 | 7 |
| gpt-6.2-sol | 0 | 1 | 9 |
| gpt-5.2 | 0 | 0 | 5 |
| gpt-6-luna | 0 of 9 | 1 | 6 of 9 |
| gpt-4.1 | 0 of 5 | 0 of 7 | 2 of 6 |

First draw of each. "of N" gives the number of readable answers when not all were readable. Both draws are in [run2/table.txt](run2/table.txt).

`sh repeat.sh` now scores the second run too and fails on any difference.

## Limits

- We planted the errors. The functions are short. There are five models now, but still one vendor.
- The 10 of 10 real fixes in the pilot is one draw and did not repeat.
- No domain scientist has checked the formulas.
- The ten real fixes ran as isolated functions, not as full releases.
- The seals use our own clock. The scoring rules were fixed after the first replies.
- Two real cases are not clear bugs. See [the case notes](state.md).

## Files

| File | Content |
|---|---|
| `faults.tsv`, `history.tsv` | planted faults and real fixes: versions, edits, reference values |
| `runs.tsv`, `paired.tsv` | every prompt, answer and score |
| `parent_tests.tsv` | what the projects' tests demanded before each real fix |
| `seals/` | checksums of the lists and prompts |
| `harness/` | scorer and runner |
| `run2/` | second run: plan, prompts, ledgers, scorer wrapper, tables and [results](run2/RESULTS.md) |
| `pilot.md`, `state.md` | full report and case notes |

## Licences

- Code in `harness/`, `run2/` and `repeat.sh`: BSD 3-Clause, see `LICENSE`.
- Our text and data: CC BY 4.0, see `LICENSE-DATA`.
- Quoted source code and documentation of other packages keeps the licence of its package, also inside the data files. See [licences](licences/README.md). The old ht files and pingouin use the GPL.
