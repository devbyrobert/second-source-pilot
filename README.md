# Can a test repeat a scientific error?

A pilot of one day (25 December 2026). AI agents built it. The author is Robert Mukhametov.

## Repeat the score

```sh
sh repeat.sh
```

It needs `uv` or Python 3.12. It downloads the pinned packages from PyPI once. After that it runs offline. It calls no model, needs no key and costs nothing. It scores every saved answer again and compares the result with the saved ledger. One `INVALID` line is expected: one reply in the third paired draw is not complete.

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

## Limits

- We planted the errors. The functions are short. There is one model from one vendor.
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
| `pilot.md`, `state.md` | full report and case notes |

## Licences

- Code in `harness/` and `repeat.sh`: BSD 3-Clause, see `LICENSE`.
- Our text and data: CC BY 4.0, see `LICENSE-DATA`.
- Quoted source code and documentation of other packages keeps the licence of its package, also inside the data files. See [licences](licences/README.md). The old ht files and pingouin use the GPL.
