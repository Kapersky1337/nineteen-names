# Nineteen labels and a one-step margin

Independent exact check of the published list transcriptions, by Zeel Patel

Place each of 19 labels on a circle exactly once. For every observed step read clockwise to the next requested label and count how many other labels pass in between. An immediate repeat costs zero. The walk continues for as many laps as needed. Each row ends at its final observed label, with no added closing step.

## Results

With the stated directions the sole best circle in all three readings is 1 through 19 in order. Rotation is immaterial. A different circle wins second place by itself, one skipped label behind, in all three readings.

| Reading | Minimum | Next distinct circle | Joint minima with pair directions free | Single-face deletions retaining natural order among minima |
| --- | ---: | ---: | ---: | ---: |
| Edited | 75 | 76 | 4 | 11 of 14 |
| Restored | 111 | 112 | 4 | 9 of 14 |
| Alternative | 125 | 126 | 5 | 9 of 14 |

The second circle, starting at 1, is

    1 2 10 11 3 4 5 6 7 8 12 13 14 15 16 17 18 19 9

### What decides the winner

The second circle skips two extra items on HT85a and sixteen extra on HT85b. It saves two on HT122a, eight on HT10a and seven on HT6b. Every other row costs the same. Those differences persist in all three transcriptions.

If the two HT85 rows carry a common weight *w* and all other rows have unit weight, the second circle's disadvantage is **18w − 17**. At *w* = 17/18, an exhaustive search with integer weights 17 and 18 finds exactly these two optima. The natural circle costs zero on both HT85 rows. Every rival has a nonnegative cost there. Hence the natural circle wins uniquely above that threshold, ties at the threshold and loses below it. This is a sensitivity test. The value 17/18 has no proposed historical significance.

HT9b repeats HT9a's 14 → 15 → 16 → 17 sequence. Removing HT9b retains the unique natural optimum in the edited reading. Under the two other readings the natural order loses by five skips, to two tied circles in each case. See `sensitivity.csv` for all individual deletions.

### Direction and transcription choices

`faces.json` contains the literal FACES rows from the study's order.py. HT13, HT10a and HT6b are reversed after making any transcription changes. HT93a and HT3 remain present. Each out-and-back contributes 17 in every circle.

| Case | HT122a before directional changes | HT10a before directional changes |
| --- | --- | --- |
| Edited | 3 4 6 13 14 15 19 1 | 7 3 1 9 |
| Restored | 3 4 6 13 16 14 19 15 19 1 | 7 3 3 1 9 |
| Alternative | 3 4 6 13 16 14 19 15 19 1 | 3 7 3 1 9 |

In `verified.json`, suffixes 0 through 15 encode reversals of the two-label rows. Add 1 for HT7a, 2 for HT49a, 4 for HT122b and 8 for PH31a. Across those choices global optima occur only at settings 0, 2 and 8. Setting 2 swaps 18 and 19 in the natural order. Setting 8 adds two circles in the edited and restored readings, three in the alternative. That file contains every optimal circle for every setting.

Uniqueness depends on the scoring rule and directions. The exercise does not identify the labels, establish a historical itinerary or measure statistical significance.

## How the independent search works

The C++ solver fixes label 1 at slot zero and recursively extends each ordered prefix. It never merges two prefixes. An opposite pair of steps between distinct labels has fixed cost 17, so such pairs are credited immediately. Each remaining step is priced exactly when its second endpoint is placed.

For pruning, relax only those steps whose two endpoints remain unplaced. They all have nonnegative cost. If the next free slot is *k*, placing a future label *v* at slot *k+r* gives these costs for its steps to an already placed label *u* at slot *i*.

- A step from *u* to *v* costs *k − i − 1 + r*.
- A step from *v* to *u* costs *19 − k + i − 1 − r*.

Adding all these terms gives a constant and a slope times *r* for each future label. Assign the largest slope to the earliest free slot, the next largest to the next slot and so on. Exchanging an inverted pair cannot increase that sum. The result minimizes the relaxed problem and therefore bounds every completion from below. Prune only when this bound strictly exceeds the best complete score seen. All optimal ties survive.

The second-place search excludes the ascending circle. Weight checks use integer copies of rows, which avoids floating-point tolerances. All emitted circles are rescored by a separate step-by-step Python walk. Complete enumeration on small instances of two to eight labels agrees on costs, counts and all minimizing orders in 224 ordinary cases and 192 cases excluding the natural order.

## Reproduce

Use Python 3 and a C++20 compiler. All inputs are local and require no external packages.

```sh
sh run.sh
```

An optional argument pointing to the source order.py checks every row against its FACES literal without importing or executing that file. The run regenerates `verified.json`, `runnerup.txt`, `sensitivity.csv`, `weights.json` and `verification.txt`. Raw solver rows contain the case name, minimum, number of minimizing circles, visited prefix count and each minimizing circle as a comma-separated list.

### A second calculation

[The subset calculation](laps.cpp) fixes label 1 at position zero and considers all 18! directed circles, without listing them individually. For each non-repeated transition a → b, the number of skipped positions equals position(b) − position(a) − 1, plus 19 if b was placed before a. When appending a label at position i, charge i times its incoming count minus i times its outgoing count. Add 19 for each of its outgoing edges whose end has already been placed. The remaining cost depends only on which labels have been placed. The program records the best remaining cost and the number of continuations that attain it. [The comparison](compare.py) checks the minimum, count and a witness against direct search in all 48 settings. The two searches share the same readings of the tablets.

For the source and editorial decisions, see the [study](../README.md) and [Davis and Valério, 2020](https://doi.org/10.2307/j.ctv1q26kwq.9), Tables 6–8 and note 18. The repeated-visit rule here differs from the single-pass rule used there. It counts all transitions, including the two fixed 17-skip returns. Subtract 34 from the edited score of 75 to recover the original 41.
