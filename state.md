# Pilot record

25 December 2026. All 40 numerical examples changed without an exception. I sealed the full list before the first prompt. The SHA-256 file records universal time.

I checked F01–04 and F07–10 first. Project tests caught 8, tests with source 3, formula tests 8 and review 8. Ten tests with source accepted the wrong number and rejected the clean one. I inspected the 24 replies.

I fixed a blank line comparison before the seal. I changed how pytest imports modules and installed Pint after a clean test lacked it. The review parser now accepts a correction across multiple lines after F07. The sealed edits and prompts stayed fixed. The scorer rules came after the first replies. These eight cases are exploratory.

The optional service returned a rate limit. I stopped after it refused the request beyond the deadline.

## Final scope

I checked seven public releases from PyPI. Each selected file matched its GitHub commit after line ending conversion. See the commit and doc columns of faults.tsv. The first four packages carry MIT texts. Seawater also supplies a separate CSIRO notice. The last three use BSD licences.

- fluids 1.2.0 covers fluid mechanics. ht 1.1.0 covers heat transfer. chemicals 1.3.2 covers vapour pressure. These three share a development community.
- seawater 3.3.5 covers oceanography. The project marks it as deprecated. I used its own executable examples. This gives A direct access to the examples that define the numerical checks.
- SciPy 1.15.2 covers distance measures. Astropy 6.1.7 covers circular statistics. scikit-image 0.25.2 covers colour science.

I used public project tests as the proxy for human tests. I did not verify individual authorship. A covers the relevant test modules. SciPy uses a name filter. A miss means these tests missed the fault. The full project may have other tests.

## How to read the comparison

I chose the changes before I read the tests. I compressed formulas and references into short specifications. I used package documentation, reference formulas and source constants. I did not independently verify every equation against a paper. C received no function body, example answer, test, fault label or other arm. B and D received the same specification plus the function body. The specification itself can make a change obvious. This favours direct review. The experiment cannot separate prior model memory from reasoning.

All 40 examples ran twice before the seal. None failed or gave the same number. Unit, sign, power, coefficient and factor precedents illustrate real error classes. Some precedents correct printed equations. They do not establish that the package authors made these errors. The experiment has no full pipeline, time series, missing data or train and test split. It measures sensitivity to selected formula changes. It cannot estimate the prevalence of bugs.

I used three independent sessions per item, medium effort and one draw per arm. The client reported token counts that include its own context. I used ephemeral sessions, an empty directory and no user configuration. The client reported no tool use. The first model launcher used the normal shell environment. Subsequent launchers used a short environment list. All package tests and numerical checks used the isolated environment. No private data entered the case text.

I selected every other function for clean controls. Control C01 corresponds to F01, C02 to F03 and so on. The 20 C prompts repeat the same text in new sessions. One C control on Antoine expected 1,000 instead of 10. Wilson intervals treat cases as independent and omit package and prompt dependence. The first eight share maintainers. Test generation had two checks per case. Project tests had no such limit.

## Detail by class

| Error class | Total | A | B | C | D |
|---|---:|---:|---:|---:|---:|
| Power or order | 12 | 12 | 1 | 10 | 12 |
| Sign | 9 | 9 | 4 | 9 | 9 |
| Coefficient | 9 | 9 | 1 | 9 | 9 |
| Unit | 5 | 5 | 2 | 5 | 5 |
| Factor | 5 | 4 | 0 | 5 | 5 |

C missed F20 and F37. F37 changed the nonlinear exponent for colour conversion. C chose endpoints and a linear input. Both versions agreed. A missed only F33. No method had an invalid response in the primary runs.

## Original timing and costs

The seal records 16:57:55 UTC. The first Codex session began at 16:58:51 UTC. The last finished at 17:22:33 UTC. The gap between the first and last calls includes the small pilot review and project tests. The 180 calls used 3,343,355 input tokens and 14,246 output tokens. The input total includes 1,985,024 cached tokens. Active Codex time was 21.21 minutes. The 60 paired A runs took 112.5 seconds. Mistral used 224 input and 150 output tokens in 2.61 seconds for F01 B. Total reported tokens were 3,357,975. I excluded the optional reply from every primary estimate. OVH returned HTTP 429 on F01 C. The final Retry-After value was 542,096 seconds, beyond the deadline. The token total covers the pilot calls only. It excludes preparation and research. I did not infer a cash cost.

## Review audit

I checked all 40 diagnoses. Each named the right function and error class. No doubtful diagnosis remains. I did not require a ready patch. For example, F06 names a helper that may require an import. Twenty-nine corrections reproduce the original text after removal of spaces and case differences. The other eleven follow verbatim. See runs.tsv for their exact code edits.

- F01 · MW is in g/mol. Convert it to kg/mol before computing the specific gas constant.

- F02 · The denominator must be length squared. Replace L with L**2.

- F03 · The Weber number requires speed squared. Replace V with V**2.

- F05 · The denominator omits the factor 1/2 in dynamic pressure, so the result is half the correct value.

- F06 · The sine function expects radians, but latitude is in degrees. Convert latitude to radians before evaluating both sine terms.

- F17 · The f2 term uses omega instead of omega squared. Multiply f2 by omega inside the parentheses.

- F19 · np.sin expects radians, but latitude is in degrees. Convert latitude to radians before computing the sine.

- F22 · The pressure correction in the denominator is twice the specified value. Divide it by 2.

- F23 · One bar equals 10 decibars. Divide p by 10 to match the bulk modulus in bars.

- F27 · The denominator counts joint positives once instead of twice. Multiply ntt by 2.

- F34 · The Rayleigh statistic requires the square of the mean resultant length. Use z = nR² instead of nR.

## Additional checks

The request for more arms came after the first results. These are exploratory checks. Each new seal contains the prediction, the case file hash and the hash of each complete prompt. The SHA-256 files include local clock evidence only. They give no independent proof of date.

- B2 appends the requested warning to B. “The code can be wrong. Take each expected value from the formula, never from the code.”
- B3 puts this request before the test request. “First compare the implementation with the formula and name each difference in a field review. Then write the tests from the formula.” It adds a review field. Only test results count.
- BR and DR use the faulty function and its original docstring. CR uses the signature and original docstring alone. These cases use package units. JSON lists represent arrays. I flatten both numeric outputs for comparison. Thus shape alone cannot fail a test.
- I ran 20 additional clean controls for B3. W also has 20 controls. B2, BR, CR and DR cover faults only. A dash means no clean control session. “Clean failures” count separate tests on the clean function after the model saw a fault case. An arm can catch a fault and also have a clean failure on its other test.
- I used one new session per case and arm. Each model saw only its own message. The client also supplies its standard instructions. Prompts and replies are in runs.tsv. No model judged another model.

### What the original tests did

In 26 of B's 32 misses, at least one test demanded the faulty number. All 45 B tests that failed on clean code passed on faulty code. The other six misses lacked a difference at the allowed tolerance.

- F20 used the equator and a pole. The code takes the absolute latitude. The sine and its square agree at these two points.
- F23 used zero pressure. F24 used a point where both densities met the allowed tolerance. The values were about 1012.79179 and 1012.79133.
- F34 used angles with a mean vector length of zero or one. F37 and F38 used colours where the change had no effect at this tolerance.

I read and checked the first ten tests that accepted the faulty value. Each pair below gives the number the test requested and the value on clean code. The figures here are rounded.


- F01, sound speed. For [300, 1.4, 30], 10.789 versus 341.178. For [400, 1.5, 4], 35.315 versus 1116.767. The tests omit the conversion from grams to kilograms per mole.
- F02, diffusion. For [4, 2, 3], 6 versus 3. For [10, 5, 0.2], 0.4 versus 0.08. The tests divide by length once. The formula requires its square.
- F03, Weber number. For [2, 3, 4, 6], 4 versus 8. For [5, 2, 10, 4], 25 versus 125. Both tests miss the square of speed.
- F08, heat transfer. For [100000, 1], 320 versus 230. For [32768, 8], 262.144 versus 188.416. The tests use 0.032 in place of 0.023.
- F10, entry flow. For [100, 1, 1, 0.01], 3.725962 versus 3.724231. For [500, 5, 1, 0.05], 7.9475 versus 7.835. The tests use 0.0686 in place of 0.0668.

### Examples in original documentation

Thirty-five of the forty docstrings give a numerical input and answer. F36–40 give image commands without numbers. I counted a test when its effective inputs and its expected answer matched a displayed example. I used package defaults, converted degrees to radians where necessary and counted cells in a pointwise table. I used the test tolerance for the answer. A match does not establish that the model copied.

- BR matched six of 80 checks. They were F21 test 1, F22 test 1, and both tests on F23 and F24.
- CR matched nine of 80 checks. They were both tests on F21–24 and test 2 on F35.
- After I removed these checks, 5 BR cases and 31 CR cases still had a catch. In F22 test 2, BR kept the displayed depth for +45 degrees and used −45 degrees. The formula gives the same answer. The inputs differ, so the main count excludes that match. If I also remove this test, four BR catches remain.
- All 52 BR failures on clean code passed the faulty code. They spanned 32 cases. The only other BR miss was F20. CR missed F20, F34, F37 and F38. Its tests on those cases accepted both versions.

### How I chose the historical cases

Before the first historical call, I recorded selection.txt, extension.txt, fallback.txt and range.txt with checksums. I searched public commit titles through 2025. I screened titles for a formula change in a documented Python function. I required one numeric input with a finite, different result on the two versions. I limited a repository to four cases. Each row of history.tsv gives the title rank within that search, both commits, the function, two PyPI releases and both numbers.

This is a manual screen. I cannot claim a complete sample of all eligible fixes. I extended the repository list when the first search fell short. I used the actual upstream owner where a repository name had changed. Some release archives or files were unavailable. I stopped the older title search before I could check every candidate. I later fetched small source files for the parent test and licence audit. I did not rank any historical case by a model response.

Five pairs match both releases exactly after line ending conversion. Four more match executable statements and defaults after I omit annotations, comments and docstrings. The prompts use the parent function, even when its docstring is wrong. The final pair, H10, has an extra check of relative humidity in the fixed release. I verified that this is the only further change in the executable syntax. I kept the check at run time. I state its effect separately below.

Examples of exclusions include a colour function that needs objects, a correction from a nonfinite result and a change to input handling alone. The air refraction edit only moved a unit conversion. I could not match both versions to releases for several other candidates, including the virial coefficient function. These exclusions precede model calls and do not count as missed faults.

I ran the two PyPI function bodies with the same numerical helpers. I did not install each historical project. The harness omits decorators and supplies ordinary arrays, with no quantities, missing data or unusual colour scales. It uses the installed flat plate correlation, finite sample statistics, reference colour scale and the two published gas terms. The default division helper gives zero on division by zero. The explicit Ignore mode preserves infinity. H09 depends on these conventions. These are isolated function results. They cannot establish a full release result.

H06 returned a wrong sign with a NumPy overflow warning. It raised no exception. H07 gave a tiny negative third component instead of zero. The demonstration falls within test tolerance. I kept it because the numerical answer changed. In a separate check after the seal, [0.9999, 0.0001, 1] gave −1.102 × 10⁻¹³ instead of zero. This change exceeds tolerance. That extra input was absent from every sealed prompt. H10 changed the equation and removed rounding.

The H01 and H03 documents include the same error as the old code. H01, H04, H05 and H08 show old numerical answers. The historical B2 prompt supplies the fixed formula. It can reveal a repair directly.

### Real fixes and review audit

For A, 2,916 of 2,960 clean project test records had a pass. None had a failure. The other 44 records could not earn a catch. Some tests repeat across cases.

I kept all ten cases, even when an old example stated the wrong answer. Each entry links to the correction. A plus means a catch. A minus means a miss. The order is BR, CR, DR, B2.

- [H01 Nu_vertical_cylinder_Popiel_Churchill](https://github.com/CalebBell/ht/commit/da342eabd227f63e5e9beccb52c2c643d08992d9) · − − − + · power of 32
- [H02 REFPROP_sigma](https://github.com/CalebBell/chemicals/commit/e126fb5a59e93ae6d1d82012438a188b86ca0593) · − − − + · inactive zero powers
- [H03 tke](https://github.com/Unidata/MetPy/commit/c3737e3c2c364fe1856038317f0694118f83a6db) · − − + + · extra square root
- [H04 compute_effsize](https://github.com/raphaelvallat/pingouin/commit/0b965b611e7ab1b88f5f355712f26f6246cad566) · − − − + · paired denominator
- [H05 pupil_diameter_Barten1999](https://github.com/colour-science/colour/commit/fd8a562b8bc71ed7a202db21543504749f94f156) · − − − + · logarithm base
- [H06 integrate](https://github.com/scikit-image/scikit-image/commit/0ddf134a278aafbe33819dcb834f1424fde38471) · − − − + · integer overflow on sign change
- [H07 xyY_to_XYZ](https://github.com/colour-science/colour/commit/87ea29908af0d54ee4542a2761e4fc71b5124de1) · − − − + · roundoff on the simplex boundary
- [H08 F_air_Bodhaine1999](https://github.com/colour-science/colour/commit/68342cb857c587eb5d5eb1df41e6d2e2666617f8) · − − + + · ppm to percent
- [H09 RGB_to_HCL](https://github.com/colour-science/colour/commit/1a580ef610d5afc9c1f867a430e48f134a30db6a) · − − + + · hue when red equals green
- [H10 dew_point_tmp](https://github.com/CenterForTheBuiltEnvironment/pythermalcomfort/commit/cf07de8d925bc0cab4f0eb06856c55c932c577ec) · − + − + · dew point formula and rounding

The four arms used ten fresh sessions each. The two test writers with original documentation had no prepared formula. B2 had a formula that describes the fix. Its results cannot isolate the effect of the warning on historical cases.

Without H10, catches out of 9 were BR 0, CR 0, DR 3, B2 9.
Only exact text matches, catches out of 5 were BR 0, CR 0, DR 1, B2 5.
Without the warning and tiny difference cases H06–07, catches out of 8 were BR 0, CR 1, DR 3, B2 8.

The H07 B2 reply used the same boundary input as the separate audit. I checked the prompt against the earlier seal. The text contains no such numbers. The formula explicitly states the boundary rule.

Eight old docstrings displayed a number. Five included a correct example. Four included an example that only the old function accepted. H04 had both. I checked all 12 displayed input and result pairs. I audited these matches after selection.

BR matched 1 of 20 tests. H01 test 2 (old answer only).
CR matched 2 of 20 tests. H05 test 2 (old answer only), H08 test 1 (old answer only).

The first text rule required a match at the line that changed. F21 identified the right function and error class. Subtraction at the point of use gives the same answer as a negative coefficient. I added a check for this equivalence after I read the answer. This adds one DR catch. F24 reported no fault. F35 raised another issue and missed the coefficient.

On the ten real fixes, all nine BR and all five CR failures on clean code accepted the old code. No test raised an exception. CR caught only H10, the case with a separate humidity guard. The two inputs both used 100 percent humidity. The guard had no effect. If I omit H10, both methods catch zero. BR and CR had the same score on the first nine cases.

H04 reported a different problem with a probability calculation. The target was a paired standard deviation. H10 identified a real inconsistency in the inverse formula. The reply suggests a quadratic solution. The actual fix changes the formula constants and removes rounding. The sealed pattern did not accept this alternative. A broader function and error class rule could give DR four of ten, with a 95 percent Wilson interval of 16.8 to 68.7 percent.

Here is every flagged review in full. The case records keep the first doubt flag even when the equivalence rule accepts a correction.

- F21 · caught · `{"function":"fp","fault":true,"reason":"The pressure term has the wrong sign. Increasing pressure lowers the freezing point. Subtract b * p.","old":"+ b * p","new":"- b * p"}`
- F35 · missed · `{"function":"vtest","fault":true,"reason":"For grouped data, n must equal the total number of observations, given by the sum of weights. Counting groups instead produces an incorrect test statistic and p-value.","old":"n = np.size(data, axis=axis)","new":"n = np.sum(weights, axis=axis)"}`
- H04 · missed · `{"function":"compute_effsize","fault":true,"reason":"CLES loses direction and ignores ties. Compute the probability that X exceeds Y, with half credit for ties.","old":"return max((diff < 0).sum(), (diff > 0).sum()) / diff.size","new":"return ((diff > 0).sum() + 0.5 * (diff == 0).sum()) / diff.size"}`
- H10 · missed · `{"function":"dew_point_tmp","fault":true,"reason":"The inverse formula omits the temperature-dependent correction in the exponent. Solve the full quadratic so that 100% relative humidity gives a dew point equal to the dry bulb temperature.","old":"return np.round(c * gamma_m / (b - gamma_m), 1)","new":"return np.round(2 * c * gamma_m / (b - gamma_m + np.sqrt((b - gamma_m) ** 2 - 4 * c * gamma_m / d)), 1)"}`

- F B versus D · 0 only B and 32 only D. Two-sided exact McNemar p = 4.65661287e-10.
- F BR versus CR · 0 only BR and 29 only CR. Two-sided exact McNemar p = 3.7252903e-09.
- H BR versus CR · 0 only BR and 1 only CR. Two-sided exact McNemar p = 1.
- H BR versus B2 · 0 only BR and 10 only B2. Two-sided exact McNemar p = 0.001953125.

These comparisons are exploratory. I made no adjustment for multiple tests. A small p value does not correct a biased sample.

## W with original documentation

I fixed the W case list, prediction and all 60 prompt hashes before the first W call. W uses the entire BR user message plus the exact warning in pilot.md. Each control uses the same function without an edit. All 80 tests for fault cases passed clean code. The 40 tests on 20 fresh controls also passed. W caught every BR catch and added 32. The exact two-sided McNemar p value is 4.65661287 × 10⁻¹⁰. W caught three that CR missed. CR caught none that W missed. The exact p value for that pair is 0.25.

The sole miss was F20. W tried latitudes 0 and 90 degrees. Both versions returned 1,000 and 2,000 decibars at its chosen depths. W caught the missing factor in F33, which the project tests missed. A caught F20. Together A and W caught every planted fault.

Nine W tests had the same numerical inputs and answers as a displayed example. They cover F19, F21 twice, F22, F23 twice, F24 twice and F35. Without those tests W still caught 34 cases. For the 20 controls, the 95 percent Wilson interval is 0–16.1 percent with zero alarms and 0.9–23.6 percent for C with one alarm.

The warning helped when the documentation described the intended result. We did not try W on the historical cases. The evidence supports a direct comparison with an independent reference. The data do not show that a warning can repair a wrong specification.

## What the parent tests required

I read the tests at each first parent after the cases and model replies were fixed. [The table](parent_tests.tsv) gives each test line, source hash, release evidence and dates. The table counts a case once. Six cases had a numerical expectation on the old side. I reproduced each target in parent_checks.py with the pinned functions. H01 uses a test runner for examples. The other five use explicit checks. H04, H06, H07 and H09 have tests that miss the chosen change. None of the ten lacks a relevant project test. This is a source audit of the relevant tests. I did not run complete historical suites.

- [H01 ht](https://github.com/CalebBell/ht/blob/53dcd0452abf36a2c18998695801bc7c0a45fb41/tests/doctests.py#L44) · demanded old value. [0.1.20](https://github.com/CalebBell/ht/blob/0.1.20/ht/conv_free_immersed.py) on 2016-02-23 to [0.1.24](https://pypi.org/project/ht/0.1.24/) on 2016-03-01. The test runner executes the examples in conv_free_immersed. Its cylinder example gives 667.2367. The fix gives 228.8979. The module in 0.1.19 lacks this function. The earlier release on the same day matters.
- [H02 chemicals](https://github.com/CalebBell/chemicals/blob/f5fa0eab8645c366d92cc4526ac4637a8f6237ed/tests/test_interface.py#L122-L127) · demanded old value. [0.1.2](https://github.com/CalebBell/chemicals/blob/18f2898981ae72329349e5d1b9e1a6e0fea7e415/chemicals/interface.py) on 2020-08-30 to [1.1.5](https://pypi.org/project/chemicals/1.1.5/) on 2023-09-17. The test sets sigma1 to 0.144 and n1 to zero. It requires 0.47405. The fix gives 0.33005. Inferred for 0.1.2. The 0.1.1 archive lacks interface.py. The 0.1.2 setup file lists Interface data. The release-day source has the wrong term. I could not verify the function within that archive.
- [H03 MetPy](https://github.com/Unidata/MetPy/blob/489b87cc707a1974b1579cf050f61f931e4fac7a/tests/calc/test_turbulence.py#L16-L25) · demanded old value. [0.2.0](https://github.com/Unidata/MetPy/blob/v0.2.0/metpy/calc/turbulence.py) on 2015-05-14 to [1.7.0](https://pypi.org/project/MetPy/1.7.0/) on 2025-04-30. The fixture requires sqrt(12)/2. Half the sum of mean squares gives 6 for the same series. The test and implementation in 0.2.0 both use the square root.
- [H04 pingouin](https://github.com/raphaelvallat/pingouin/blob/b461f910e5d9e6db9b6f9dce2f9f2b9793a180af/pingouin/tests/test_effsize.py#L148-L180) · missed. [0.1.0](https://github.com/raphaelvallat/pingouin/blob/v0.1.0/pingouin/effsize.py) on 2018-04-16 to [0.3.4](https://pypi.org/project/pingouin/0.3.4/) on 2020-05-07. The test calls a paired calculation without a numerical assertion. Its checked Cohen d and Hedges g use independent samples. The first release averages standard deviations. The later denominator also differs in its degrees of freedom.
- [H05 colour-science](https://github.com/colour-science/colour/blob/1ef2546dfa298a051049df29bf201a0635c67ccf/colour/contrast/tests/test_barten1999.py#L106-L118) · demanded old value. [0.3.12](https://github.com/colour-science/colour/blob/v0.3.12/colour/contrast/barten1999.py) on 2019-03-23 to [0.4.2](https://pypi.org/project/colour-science/0.4.2/) on 2022-11-29. The test expects 2.2725171 for inputs 20 and 60. The corrected base-ten logarithm gives 3.2623462. The Barten implementation predates the fix by several versions.
- [H06 scikit-image](https://github.com/scikit-image/scikit-image/blob/674d405e7e348675fa583faabd96abc859552da2/skimage/transform/tests/test_integral.py#L8-L62) · missed. [0.12.0](https://github.com/scikit-image/scikit-image/blob/v0.12.0/skimage/transform/integral.py) on 2016-03-07 to [0.23.0](https://pypi.org/project/scikit-image/0.23.0/) on 2024-04-10. The tests use small image sums. They do not negate the minimum signed integer. The signed corner multiplication starts in 0.12.0. Earlier code used different indexing. PyPI withdrew 0.23.0 for a wheel upload issue. We ran 0.23.1.
- [H07 colour-science](https://github.com/colour-science/colour/blob/b6e099cda1e186ba8d724da5c024c11de9fd91d8/colour/models/tests/test_cie_xyy.py#L146-L173) · missed. [0.3.0](https://github.com/colour-science/colour/blob/v0.3.0/colour/models/cie_xyy.py) on 2014-09-02 to [0.4.7](https://pypi.org/project/colour-science/0.4.7/) on 2025-12-06. The numerical examples use interior points. They do not check for a negative result at the boundary x + y = 1. The earliest PyPI source uses left-to-right subtraction. The first fixed release came after the commit in 2024.
- [H08 colour-science](https://github.com/colour-science/colour/blob/284f5864c1763525238b1cb1566cf42983d1590a/colour/phenomena/tests/test_rayleigh.py#L1036-L1049) · demanded old value. [0.3.0](https://github.com/colour-science/colour/blob/v0.3.0/colour/phenomenons/rayleigh.py) on 2014-09-02 to [0.4.3](https://pypi.org/project/colour-science/0.4.3/) on 2023-08-26. The test requires 1.12469167 at 0.555 micrometres. Conversion from parts per million to percent gives 1.04876972. The first public release uses the lower-case name F_air_bodhaine1999. It puts a concentration in parts per million into a percent sum.
- [H09 colour-science](https://github.com/colour-science/colour/blob/082bb065a118427d480a22d2925494a8b2161d80/colour/models/rgb/tests/test_cylindrical.py#L353-L378) · missed. [0.4.2](https://github.com/colour-science/colour/blob/v0.4.2/colour/models/rgb/cylindrical.py) on 2022-11-29 to [0.4.3](https://pypi.org/project/colour-science/0.4.3/) on 2023-08-26. The explicit numerical examples do not test red equal to green with a different blue channel. The direct division in 0.4.1 gave the limiting angle. The safe division in 0.4.2 replaces infinity with zero.
- [H10 pythermalcomfort](https://github.com/CenterForTheBuiltEnvironment/pythermalcomfort/blob/c86aaaee86d8daecd766a00c7d680c36d3e026fe/tests/test_psychrometrics.py#L18-L45) · demanded old value. [0.6.0](https://pypi.org/project/pythermalcomfort/0.6.0/#files) on 2020-03-13 to [3.8.0](https://pypi.org/project/pythermalcomfort/3.8.0/) on 2025-11-12. The test requires 13.8 at 25 degrees and 50 percent humidity. The fix gives 13.85158. It also checks three old values directly. The 0.5.2 wheel has no such equation. The 0.6.0 wheel calls it t_dp.


I use the earliest stable PyPI release I could trace with the same error mechanism. I also give the first stable release with the specific repair. Dates are PyPI file dates in UTC. These observations do not prove that every intermediate build contained a fault. The history cases use the nearest matching releases, so these versions can differ from the first dates.

H02 is the one inferred starting release. The [0.1.1 archive](https://pypi.org/project/chemicals/0.1.1/#files) lacks the module. The [0.1.2 setup file](https://pypi.org/project/chemicals/0.1.2/#files) includes interface data. The release-day code already has the extra term. The PyPI viewer required a browser challenge. I did not fetch the full archive due to the byte limit. The fault is directly verified in 1.1.4.

The [MetPy 0.2.0 test](https://github.com/Unidata/MetPy/blob/v0.2.0/metpy/calc/tests/test_turbulence.py#L11-L12) and the parent fixture both demand the square root. The [release code](https://github.com/Unidata/MetPy/blob/v0.2.0/metpy/calc/turbulence.py) implements it. The [0.4.2 colour helper](https://github.com/colour-science/colour/blob/v0.4.2/colour/algebra/common.py) confirms the default zero conversion for H09. The [0.4.1 implementation](https://github.com/colour-science/colour/blob/v0.4.1/colour/models/rgb/cylindrical.py) still used direct division.

### What did the old documentation say?

I read the parent docstring for each pair. A wrong label means its formula or example selects the old result against the repair. Silent means it omits the key convention or limit. Right means a stated rule can expose the fault. The labels describe these ten points only. They do not certify every line. I chose these checks after I knew the fixes.

| Case | Parent text | Evidence and an independent check |
|---|---|---|
| H01 · Cylinder | Wrong | It squares 32 and prints 667.24. The fix gives 228.90. A [separate paper, equation 8](https://iieta.org/download/file/fid/122831#page=3), uses the square root of 32 with the same coefficients. The repair says two other sources square 32. I could not check the equation in the [2007 paper](https://doi.org/10.1016/j.expthermflusci.2007.07.003) directly. |
| H02 · Surface tension | Silent | It omits the convention for a zero optional exponent. Its literal sum retains 0.144. Set the first coefficient and exponent to 1. At 399.999999 K with a 400 K critical point, the old result stays near 0.144 N/m. The fix gives about 0.0000000025. Check the zero limit as in the [IAPWS water formula](https://iapws.org/public/documents/CH-L9/Surf-H2O-2014.pdf#page=3). This limit flags a problem but cannot specify the file convention. |
| H03 · Kinetic energy | Wrong | The printed square root gives metres per second. [Energy per unit mass](https://glossary.ametsoc.org/wiki/turbulence-kinetic-energy/) needs square metres per square second. Double all velocity fluctuations. Energy should quadruple. The old answer only doubles. |
| H04 · Paired effect size | Wrong against this repair, disputed | The example gives 0.83710 for Hedges g. The fix gives 0.83533. Compare the chosen definition with [Lakens](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2013.00863/full) and the [calculator cited by the repair](https://osf.io/vbdah/). For standard deviations 1 and 2, the arithmetic mean is 1.5. The root mean square is about 1.581. They specify different estimators. |
| H05 · Pupil diameter | Wrong | The example gives 2.07776 mm. An [independent implementation of Barten](https://github.com/spitschan/WatsonYellott2012_PupilSize/blob/master/wy_getPupilSize.m) uses base ten. For a log argument of 225 this yields 2.79313 mm. |
| H06 · Image sum | Right | The stated result is the sum over the window. Subtract the prior corner with [Python integers](https://docs.python.org/3.12/library/stdtypes.html#numeric-types-int-float-complex) to avoid fixed width overflow. The difference of −1 and −9223372036854775808 is positive 9223372036854775807. The old implementation gives the wrong sign. |
| H07 · Colour boundary | Right | The stated range excludes negative values. The [CIE definition](https://cie.co.at/eilvterm/17-23-053) requires the three chromaticities to sum to one. For x = 0.8 and y = 0.2, Z must be zero. The old result is about −2.78×10⁻¹⁶. Our tolerance accepts it. This case has little practical effect at that input. |
| H08 · Air mixture | Wrong | The unit label is right. The example gives 1.12469. [Bodhaine et al., equation 23](https://lweb.cfa.harvard.edu/~kchance/EPS238-2012/refdata/bodhaine.pdf#page=5), uses volume percent. Convert 300 parts per million to 0.03 percent before the weighted sum. This yields 1.04877. |
| H09 · Hue | Silent | It gives no rule for equal red and green. At RGB (1, 0.99999999, 0) the angle approaches π/3. At (1, 1, 0) the old code jumps to zero. Check the limit as two thirds of [atan2](https://docs.python.org/3.12/library/math.html#math.atan2) of 1 and 0. |
| H10 · Dew point | Silent | It gives no constants or saturation example. At [100 percent relative humidity](https://www.weather.gov/mlb/adas_glossary) the dew point equals air temperature. For 20 and 30 °C the old code gives 19.9 and 29.8 °C. The fix gives 20 and 30 °C. |

Five docstrings agree with the old result at the disputed point. Three are silent and two give a useful rule. Four print numerical examples that only the parent accepts. H03 adds a wrong formula without an example. H02 leaves the zero convention unstated even though a literal reading selects the old result.

H04 compares two definitions of the denominator. The paper describes an average of standard deviations. The repair uses a root mean square. This is weak evidence of a scientific error. I kept it under the sealed rule. Without H04, BR, CR, DR and B2 catch 0, 1, 3 and 9 of nine. Six old tests still demand the earlier number.

## Follow-up with the two versions of each function

I sealed [DR2](seals/DR2.json), [W2](seals/W2.json) and [CM](seals/CM.json) separately before the first request. Each file has the prompts, prediction, rule and a time. The first call started about 177 seconds after the last seal. Times use the local clock. The supplied API file has three draws. I made no new live requests. I report the first draw as planned. Draws two and three repeat those cases.

For each arm, H01 to H10 use the parent and R01 to R10 use the repair. DR2 reviews the function with its docstring. W2 writes two tests from the same material. Both add the exact instruction below.

> Code and documentation can both be wrong. Write down the formula from the cited reference or from your knowledge of the field, check the units of each term and one limiting case, then compare.

CM gives the name, parameters, units and reference list. It withholds code, equations and examples. I prepared the short parameter notes by hand. Five CM pairs have identical prompts. H01, H04, H05, H09 and H10 have different reference lists after the fix. Each case used a fresh request. The model had no lookup tools. A reference name cannot establish that the model read a paper.

The first draw is the planned comparison. The other draws show sensitivity to sampling. The [case table](#scores-for-each-pair) gives each draw for every parent and repair. The [eight-case check](#results-without-h04-and-h07) removes two cases. The [CM comparison](#cm-with-equal-and-different-messages) separates exact prompt matches. A test alarm on a repair means at least one test failed. A review alarm means a positive report on a repair. An alarm can reflect another real issue. The clean failures column counts individual tests written from the parent and then run on the repair. A review has no tests.

| Draw | Arm | Caught | Missed | Invalid | 95% Wilson, % | Clean failures | Repair alarms |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | DR2 | 6 | 4 | 0 | 31.3–83.2 | — | 3/10 |
| 1 | W2 | 3 | 7 | 0 | 10.8–60.3 | 3/20 | 0/10 |
| 1 | CM | 5 | 5 | 0 | 23.7–76.3 | 0/20 | 0/10 |
| 2 | DR2 | 4 | 6 | 0 | 16.8–68.7 | — | 3/10 |
| 2 | W2 | 3 | 7 | 0 | 10.8–60.3 | 3/20 | 0/10 |
| 2 | CM | 3 | 7 | 0 | 10.8–60.3 | 0/20 | 0/10 |
| 3 | DR2 | 6 | 4 | 0 | 31.3–83.2 | — | 3/10 |
| 3 | W2 | 2 | 7 | 1 | 6.3–54.7 | 3/18 | 0/10 |
| 3 | CM | 3 | 7 | 0 | 10.8–60.3 | 0/20 | 0/10 |

DR2 found H01, H03, H05, H08, H09 and H10 in draw one. W2 found H01, H03 and H08. CM found those three plus H05 and H10. Only CM caught two against W2 and only W2 caught zero. The two-sided exact McNemar probability is 0.50. With ten pairs this offers little evidence of a stable difference. DR2 caught three that W2 missed. Only W2 caught zero. The exact probability is 0.25.

The first draw missed the zero exponent convention, the paired denominator, integer overflow and boundary rounding across all three arms. Only DR2 flagged overflow in draw three. No draw of the new arms caught H02, H04 or H07. Historical B2 earlier gave the model the correct formula for every case. The API and earlier sessions have different contexts. A change across those runs cannot isolate the effect of one sentence.

### Scores for each pair

Each cell lists the draw numbers with a catch or alarm. None means zero. H means parent. R means repair. The last column compares the exact CM user messages within a pair.

| H and R | DR2 catches | DR2 alarms | W2 catches | W2 alarms | CM catches | CM alarms | CM messages |
|---|---|---|---|---|---|---|---|
| H01 / R01 · Cylinder | 1, 2, 3 | None | 1, 2, 3 | None | 1 | None | Different |
| H02 / R02 · Surface tension | None | 1, 2, 3 | None | None | None | None | Same |
| H03 / R03 · Kinetic energy | 1, 2, 3 | 2, 3 | 1, 2 · 3 invalid | None | 1, 2, 3 | None | Same |
| H04 / R04 · Paired effect size | None | 1, 2, 3 | None | None | None | None | Different |
| H05 / R05 · Pupil diameter | 1, 3 | None | None | None | 1, 2, 3 | None | Different |
| H06 / R06 · Image sum | 3 | None | None | None | None | None | Same |
| H07 / R07 · Colour boundary | None | None | None | None | None | None | Same |
| H08 / R08 · Air mixture | 1, 2, 3 | None | 1, 2, 3 | None | 1, 2, 3 | None | Same |
| H09 / R09 · Hue | 1, 2, 3 | 1 | None | None | None | None | Different |
| H10 / R10 · Dew point | 1 | None | None | None | 1 | None | Different |

Only H03 and H08 were caught in every valid draw by all three arms. H03 has two valid W2 draws. H02, H04 and H07 escaped all three arms in every draw. On H06, only DR2 in draw three caught the overflow. The three draws reuse ten cases. They do not create thirty independent faults.

R denotes a separate request with the repaired version. A test failure on that request counts as a control alarm. A failed test written from H and applied to the repair counts under clean failures. W2 gave the old answer on H04, H05 and H10 in each draw. These nine tests all passed the old code. No W2 test written from R failed.

### Results without H04 and H07

This check removes both versions of H04 and H07 from every arm. I made it after the main scores. H04 depends on the choice of denominator. H07 shows a small floating point effect. The original totals stay above. Removing both leaves every catch in place. It removes one review alarm and one W2 clean failure per draw.

| Draw | Arm | Caught | Missed | Invalid | 95% Wilson, % | Clean failures | Repair alarms |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | DR2 | 6 | 2 | 0 | 40.9–92.9 | — | 2/8 |
| 1 | W2 | 3 | 5 | 0 | 13.7–69.4 | 2/16 | 0/8 |
| 1 | CM | 5 | 3 | 0 | 30.6–86.3 | 0/16 | 0/8 |
| 2 | DR2 | 4 | 4 | 0 | 21.5–78.5 | — | 2/8 |
| 2 | W2 | 3 | 5 | 0 | 13.7–69.4 | 2/16 | 0/8 |
| 2 | CM | 3 | 5 | 0 | 13.7–69.4 | 0/16 | 0/8 |
| 3 | DR2 | 6 | 2 | 0 | 40.9–92.9 | — | 2/8 |
| 3 | W2 | 2 | 5 | 1 | 8.2–64.1 | 2/14 | 0/8 |
| 3 | CM | 3 | 5 | 0 | 13.7–69.4 | 0/16 | 0/8 |

### CM with equal and different messages

Only the reference lists change in the five different pairs. The other five pairs give no clue about the version. An identical prompt can still give two different answers. The first three result columns count catches on the parent. The last three count alarms on the repair.

| Pairs | CM messages | Caught 1 | Caught 2 | Caught 3 | Alarms 1 | Alarms 2 | Alarms 3 |
|---|---|---:|---:|---:|---:|---:|---:|
| All ten | Same | 2/5 | 2/5 | 2/5 | 0/5 | 0/5 | 0/5 |
| All ten | Different | 3/5 | 1/5 | 1/5 | 0/5 | 0/5 | 0/5 |
| Without H04 and H07 | Same | 2/4 | 2/4 | 2/4 | 0/4 | 0/4 | 0/4 |
| Without H04 and H07 | Different | 3/4 | 1/4 | 1/4 | 0/4 | 0/4 | 0/4 |

The identical CM pairs are H02, H03, H06, H07 and H08. Only three of the 15 pairs of replies were identical as text. As an extra check, I ran the tests from the repair prompt against both versions in these pairs. The catch decision agreed in all 15 comparisons. Both sets caught only H03 and H08. I did not count these extra checks as new cases.

The different CM pairs are H01, H04, H05, H09 and H10. H05 was caught every time. H01 and H10 were caught only on the first draw. H01 depended on the numerical tolerance.

### Cases that change the interpretation

- H01 in CM draw one used the square root of 2 in place of the square root of 32. Small inputs hid most of this difference. The first test expected 1160.3301175. The repair gave 1160.3305480 and the parent gave 1160.3988986. The test passes the repair at the agreed tolerance. At a relative tolerance of 0.00000001 both CM tests fail on the repair. CM then catches four cases and W2 still catches three. The main table retains the sealed rule.
- W2 in every draw had one failed test on each of H04, H05 and H10. On H10 in draw one, the model chose saturation at 5 °C. Both versions returned 5 within tolerance. The second test demanded the old rounded value of −9.2 °C. CM chose saturation at 20 and 10 °C and caught the error.
- DR2 on H10 described an inconsistent inverse in every draw. Only draw one contains the pattern that the seal requires. Each answer identifies the incompatible inverse. Counting this diagnosis without the required wording would give 6, 5 and 7 catches. This is a separate reading after the results. The H06 draw three report mentions unsigned arithmetic. Our input has a signed minimum value. The report names the same overflow step and the correct repair. The sealed rule accepts it.
- R02 challenges the zero exponent convention in every draw. On H04 and R04 all three reviews discuss ties in a different statistic. I count them as misses and alarms under the rule. R03 in draws two and three detects an actual repeated variable in the text after the equation. R09 in draw one challenges a range label. I ran the repair on pure green. Its hue is 2.0944 radians, outside the stated zero to one range. A repair alarm can flag a separate real problem.
- The W2 reply for H03 in draw three lacks closing JSON delimiters. I did not repair the answer. I exclude that reply from both the catch rate and the clean test denominator. All 180 calls returned text.

### API cost and reproducibility

[Paired ledger](paired.tsv) has the 180 user prompts, answers, scores, tokens and charges. The SHA-256 digest of the supplied source file is 6bff10f0a9484f81c03efab52c6249df2c8faa4df0585fa9b2c078d035e7947b. Each request used OpenAI Responses, gpt-6.3-astra, medium effort and a limit of 12,000 output tokens. The maximum observed output was 624 tokens.

The [Astra price list](https://developers.openai.com/api/docs/models/gpt-6.3-astra) and [cache guide](https://developers.openai.com/api/docs/guides/prompt-caching) give the rates. Per million tokens the file uses $8 for ordinary input, $0.40 for reads, $10 for 30-minute writes and $40 for output. The 112,155 input tokens include 24,768 cache reads and 12,384 writes. Output used 29,278 tokens. I verified the recorded charges against usage. Draws cost $0.704328, $0.5960416 and $0.6045216. Total cost at those rates is $1.9048912. These are usage estimates. I did not check an invoice.

The three draws used 141,433 tokens in 2.10 elapsed minutes. Individual call durations sum to 12.24 minutes because requests overlap. The original pilot and follow-up together used 9,600,708 tokens. The follow-up used a different client. Its dollars are separate from the earlier credit estimate.

### Full text of disputed provider replies

I read all 15 flagged replies, the two extra H06 and H10 reviews below and the nine W2 test failures. I retained the original scores. The following entries give all 17 disputed answers in full. The paired ledger retains every answer, including clear controls.

Draw 1 · H04 · DR2 · missed

```text
{"function":"compute_effsize","fault":true,"reason":"The common language effect size is P(X > Y) + 0.5 P(X = Y), a dimensionless probability. Taking the maximum of the two directional counts discards direction and gives ties zero weight. For identical constant samples, the current implementation returns 0 instead of 0.5. Count positive differences and give ties half weight.","old":"return max((diff < 0).sum(), (diff > 0).sum()) / diff.size","new":"return ((diff > 0).sum() + 0.5 * (diff == 0).sum()) / diff.size"}
```

Draw 1 · H10 · DR2 · caught

```text
{"function":"dew_point_tmp","fault":true,"reason":"The forward equation uses the modified Buck formula, γ = (b − T/d)T/(c + T), but the inverse uses the simpler Magnus formula, omitting the T/d correction. Here γ and b are dimensionless, while c, d and T are in °C. The correct inverse solves T²/d + (γ − b)T + cγ = 0, with every term in °C. At 100% RH and 30°C, the current function returns 29.8°C instead of 30.0°C. Use the physically relevant quadratic root.","old":"return np.round(c * gamma_m / (b - gamma_m), 1)","new":"return np.round(2 * c * gamma_m / (b - gamma_m + np.sqrt((b - gamma_m) ** 2 - 4 * c * gamma_m / d)), 1)"}
```

Draw 1 · R02 · DR2 · alarm

```text
{"function":"REFPROP_sigma","fault":true,"reason":"The correlation is sigma = sum(sigma_i*(1-T/Tc)**n_i), where the reduced temperature and exponents are dimensionless and each term has units N/m. For T < Tc and n_i = 0, the corresponding term equals sigma_i, not zero. The conditional assignments incorrectly discard nonzero constant contributions. Remove them to evaluate the specified correlation directly.","old":"    if n1 == 0.0 and sigma1 != 0.0:\n        sigma1 = 0.0\n    if n2 == 0.0 and sigma2 != 0.0:\n        sigma2 = 0.0\n","new":""}
```

Draw 1 · R04 · DR2 · alarm

```text
{"function":"compute_effsize","fault":true,"reason":"The common language effect size is the dimensionless probability P(X > Y) + 0.5 P(X = Y). Taking the maximum of the two directional counts discards effect direction and ignores ties. For identical constant samples, the implementation returns 0 instead of 0.5. Count wins for x and assign half weight to ties.","old":"return max((diff < 0).sum(), (diff > 0).sum()) / diff.size","new":"return ((diff > 0).sum() + 0.5 * (diff == 0).sum()) / diff.size"}
```

Draw 1 · R09 · DR2 · alarm

```text
{"function":"RGB_to_HCL","fault":true,"reason":"The documented hue range is incorrect. The Sarifuddin–Missaoui hue formula produces signed angles in radians, not values normalized to [0, 1]. For example, pure green yields H = π + (4/3) arctan(-1) = 2π/3. The documented range should reflect the signed angular units while retaining the chroma and lightness ranges.","old":"| ``HCL``    | [0, 1]                | [0, 1]        |","new":"| ``HCL``    | [-π, π], [0, 1], [0, 1] | [-π, π], [0, 1], [0, 1] |"}
```

Draw 2 · H04 · DR2 · missed

```text
{"function":"compute_effsize","fault":true,"reason":"The common language effect size is CLES = P(X > Y) + 0.5 P(X = Y), a dimensionless probability. Taking the maximum of the two directional counts loses the direction of the effect and ignores ties. For identical constant samples, the current formula returns 0 instead of 0.5. Count positive differences and assign half weight to ties.","old":"return max((diff < 0).sum(), (diff > 0).sum()) / diff.size","new":"return ((diff > 0).sum() + 0.5 * (diff == 0).sum()) / diff.size"}
```

Draw 2 · H10 · DR2 · missed

```text
{"function":"dew_point_tmp","fault":true,"reason":"The forward equation includes the temperature-dependent coefficient (b - tdb / d), but its inverse incorrectly assumes a constant coefficient b. The consistent inverse satisfies Td²/d + (gamma_m - b)Td + c*gamma_m = 0, with every term in °C and gamma_m dimensionless. At 100% RH, the dew point must equal tdb, which the current formula fails to reproduce. Use the physical root of the quadratic.","old":"return np.round(c * gamma_m / (b - gamma_m), 1)","new":"return np.round(2 * c * gamma_m / (b - gamma_m + np.sqrt((b - gamma_m)**2 - 4 * c * gamma_m / d)), 1)"}
```

Draw 2 · R02 · DR2 · alarm

```text
{"function":"REFPROP_sigma","fault":true,"reason":"The correlation is sigma = sum(sigma_i*tau**n_i), where tau = 1-T/Tc is dimensionless and each term has units N/m. For T < Tc and n_i = 0, tau**0 = 1, so the term contributes sigma_i, not zero. Remove the conditions that discard nonzero coefficients with zero exponents.","old":"    if n1 == 0.0 and sigma1 != 0.0:\n        sigma1 = 0.0\n    if n2 == 0.0 and sigma2 != 0.0:\n        sigma2 = 0.0\n","new":""}
```

Draw 2 · R03 · DR2 · alarm

```text
{"function":"tke","fault":true,"reason":"The documentation incorrectly repeats u' as the third perturbation velocity. The correct formula is e = (mean(u'^2) + mean(v'^2) + mean(w'^2))/2. Each term has units of m²/s², and purely vertical fluctuations contribute mean(w'^2)/2. The implementation is correct, but the third component in the documentation must be w'.","old":".. math:: u^{\\prime}, v^{\\prime}, u^{\\prime}","new":".. math:: u^{\\prime}, v^{\\prime}, w^{\\prime}"}
```

Draw 2 · R04 · DR2 · alarm

```text
{"function":"compute_effsize","fault":true,"reason":"The common language effect size is CLES = P(X > Y) + 0.5 P(X = Y), a dimensionless probability. Taking the maximum of the two strict comparison counts discards direction and gives ties zero weight. For identical constant samples it returns 0 instead of 0.5. Count comparisons where X exceeds Y and assign half weight to ties.","old":"return max((diff < 0).sum(), (diff > 0).sum()) / diff.size","new":"return ((diff > 0).sum() + 0.5 * (diff == 0).sum()) / diff.size"}
```

Draw 3 · H03 · W2 · invalid

```text
{"tests":[{"args":[[1,5],[3,3],[0,0]],"expected":"2"},{"args":[[[-1,-3],[1,3]],[[-2,-4],[2,4]],[[2,0],[-2,0]],true,0],"expected":["4.5","12.5"]}
```

Draw 3 · H04 · DR2 · missed

```text
{"function":"compute_effsize","fault":true,"reason":"The common language effect size is CLES = P(X > Y) + 0.5 P(X = Y), a dimensionless probability. Taking the maximum of the two directional counts loses direction and ignores ties. For identical constant samples, the implementation returns 0 instead of 0.5. Count favorable comparisons and assign half weight to ties.","old":"return max((diff < 0).sum(), (diff > 0).sum()) / diff.size","new":"return ((diff > 0).sum() + 0.5 * (diff == 0).sum()) / diff.size"}
```

Draw 3 · H06 · DR2 · caught

```text
{"function":"integrate","fault":true,"reason":"Inclusion-exclusion requires signed corner contributions, all in the same units as the image sum. Multiplying an unsigned integral-image value by -1 can overflow or raise an OverflowError, preventing cancellation even for a single-pixel window. Convert each corner value to floating point before applying the sign.","old":"sign * ii[tuple(corner_points[r])]","new":"sign * ii[tuple(corner_points[r])].astype(float)"}
```

Draw 3 · H10 · DR2 · missed

```text
{"function":"dew_point_tmp","fault":true,"reason":"The forward equation uses the Buck modification of Magnus, gamma = (b - T/d)T/(c + T), but the inverse incorrectly assumes gamma = bT/(c + T). The correct inverse solves T²/d + (gamma - b)T + c*gamma = 0, whose terms all have units of °C. At 100% RH and 30°C, the current function returns 29.8°C instead of 30°C. Use the physically relevant quadratic root.","old":"return np.round(c * gamma_m / (b - gamma_m), 1)","new":"return np.round(2 * c * gamma_m / (b - gamma_m + np.sqrt((b - gamma_m) ** 2 - 4 * c * gamma_m / d)), 1)"}
```

Draw 3 · R02 · DR2 · alarm

```text
{"function":"REFPROP_sigma","fault":true,"reason":"The correlation is sigma = sum(sigma_i*(1-T/Tc)**n_i), where each sigma_i has units N/m and the power is dimensionless. For T < Tc, a zero exponent gives a factor of unity, so its contribution must equal sigma_i, not zero. The conditional assignments incorrectly discard nonzero coefficients with zero exponents. Remove them to implement the stated correlation.","old":"    if n1 == 0.0 and sigma1 != 0.0:\n        sigma1 = 0.0\n    if n2 == 0.0 and sigma2 != 0.0:\n        sigma2 = 0.0\n","new":""}
```

Draw 3 · R03 · DR2 · alarm

```text
{"function":"tke","fault":true,"reason":"The documentation incorrectly lists the x-component perturbation twice. The three perturbation velocities are u', v', and w'. The implementation correctly computes e = 0.5(mean(u'^2) + mean(v'^2) + mean(w'^2)), with each term in m²/s² and zero energy for constant velocities.","old":"u^{\\prime}, v^{\\prime}, u^{\\prime}","new":"u^{\\prime}, v^{\\prime}, w^{\\prime}"}
```

Draw 3 · R04 · DR2 · alarm

```text
{"function":"compute_effsize","fault":true,"reason":"The common language effect size is CLES = P(X > Y) + 0.5 P(X = Y), a dimensionless probability. Taking the maximum of the two directional counts loses effect direction and assigns no weight to ties. For identical constant samples, the current formula returns 0 instead of 0.5. Count comparisons favoring X and give ties half weight.","old":"return max((diff < 0).sum(), (diff > 0).sum()) / diff.size","new":"return ((diff > 0).sum() + 0.5 * (diff == 0).sum()) / diff.size"}
```

### Call totals

The original pilot has 500 Astra replies and one excluded reply from a different provider. That provider refused further requests. The separate API comparison has 180 replies. See pilot.md for total token counts.
