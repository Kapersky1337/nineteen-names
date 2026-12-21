# Which part of a Linear A circle does the order determine?

**Zeel Patel · 21 December 2026 · Research note for discussion**

[Interactive figure](https://kapersky1337.github.io/nineteen-names/) · [Independent enumeration](replication/README.md) · [Input and circle counts](results.json) · [Skip distributions](locality.json)

## A check with two labels

Number 19 recurring labels in the order proposed by [Brent Davis and Miguel Valério, 2020, Tables 6–8](https://doi.org/10.2307/j.ctv1q26kwq.9). In their order, swap the final two, leaving every other position unchanged. The longer lists still work. On HT 9a, the step from 17 to 18 now skips 19. On PH(?) 31a, going from 12 to 19 skips one fewer label. HT 49a links 18 and 19. If that pair can run either way the total is unchanged. If it must go forward, the reversed pair takes the long way around, passing 17 other labels.

This check makes an archaeological question precise. Is there a reason, independent of the proposed route, to orient the two labels on HT 49a one way? A direction fixed by the arrangement being tested cannot independently confirm that arrangement.

## The model

Each label occupies a unique position. A row is a subsequence encountered within one traversal in one direction. It may cross the chosen origin. Start and end need not be named in advance. The final return in 2–1–2 and 12–19–12 is allowed. Removing that exception makes both impossible. These two rows add constant cost and are excluded from all scores. We count rotated and reflected copies once by fixing 1 at the start and orienting the first row forward.

A skip is an unlisted position between consecutive retained entries. A row moving 6 → 13 in the published order passes six labels. Costs add across rows, with no charge between the two faces of HT 85. For a direction inferred per face, a row of three or more distinct labels has at most one valid orientation. A two-label row takes its shorter arc. These scoring conventions are my own. They are a preference for short gaps in the hypothetical order, without evidence that gaps reflect distance or scribal effort.

| Conditions on the 14 edited rows | Circles | Lowest cost | Ties at minimum |
|---|---:|---:|---:|
| Displayed directions | 2,317,926 | 41 | 1 |
| Same, but two-label rows choose the shorter arc | 2,317,926 | 41 | 3 |
| All directions inferred | 4,675,890 | 33 | 1 |
| Infer directions but keep both HT 85 faces aligned | 3,684,288 | 41 | 3 |
| Infer directions but require 1 through 13 in sequence | 681 | 41 | 2 |
| Displayed directions, restoring entry 16 on HT 122a | 21,096 | 70 | 1 |

With directions inferred freely, 68 orders score better than the published one and 28 tie it including itself. The winner is 1–8, 13–19, 12, 11, 10, 9. Its treatment of the two faces of HT 85 is an immediate objection. It spends 13 more skips on HT 85b and saves 10 on HT 10a, five on HT 6b and six on PH(?) 31a. It is an alternative under the model, with no claim to historical priority or geographical truth.

## How much does the origin matter?

There is an especially strong competing interpretation of the six establishing faces. Lay them out on an open line, treating only the published wrap from 19 to 1 as crossing the cut. Require all other steps to increase after orienting the texts as displayed. Then HT 85a gives 1–7, HT 7a supplies 7→8, HT 85b gives 8–13, HT 122a supplies 13→14, HT 9a gives 14–18 and HT 49a supplies 18→19. The chain is complete. Only one circle survives. This extra assumption about where a list may cross the origin accounts for the difference between one and millions. The authors’ discussion of successive parts of the same tablet motivates testing strong continuity constraints.

In contrast, in the fixed-direction circular model the order 1, 16, 2, 10, 3, 11, 4, 12, 5, 17, 6, 13, 7, 18, 14, 8, 15, 19, 9 preserves every selected sequence yet shares zero neighboring pairs with 1 through 19. It is a witness to ambiguity, not a proposed replacement.

## What happened to the other three entries?

The inputs are 55 of 58 occurrences in the paper’s note 18. The numbers are the authors’ label indices. The names below the dial are representative spellings for those indices. Four spelling correspondences and the segmentation choices in the tables are accepted for this test.

* [HT 122a, lines 1–7](https://lineara.xyz/papers/GORILA-Vol1.pdf#page=243) gives 3 4 6 13 **16** 14 **19** 15 19 1. Table 8 sets aside 16 and the earlier 19. Keeping both appearances of 19 as distinct stops requires relaxing the one-pass model. Keeping 16 but only the later 19 admits 21,096 displayed-direction circles. Its unique minimum is 1–13, 16, 17, 18, 14, 15, 19. The cost of 70 is for a different input.
* [HT 10a, p. 21](https://lineara.xyz/papers/GORILA-Vol1.pdf#page=57) has an interlinear addition at .2a. In the accounting projection it gives 7 3 3 1 9, with another item between the repeated 3s in the full text. Its visual placement can give 3 7 3 1 9. The table omits the insertion. The test uses 7 3 1 9.
* [HT 9b, p. 19](https://lineara.xyz/papers/GORILA-Vol1.pdf#page=55) has an alternative A-RU reading. If it represents label 18, the row would read 14 18 15 16 17. No single circle can preserve that and the order on HT 9a. This is an incompatibility under the model. The order alone cannot decide a disputed sign.
* [HT 85, p. 133](https://lineara.xyz/papers/GORILA-Vol1.pdf#page=169) matters because real editorial changes on face b may favor an intended sequence. The model cannot tell whether the order records a route, a ledger convention or other structure.

The counts are retrospective and conditional. The later rows had already been studied in the literature, including [Facchetti, 1996](https://www.academia.edu/1239973/Comparable_Name_Lists_in_Linear_A_Giulio_Facchetti_). They are not a blind prediction set. The total number of unconstrained circles is 18! / 2. Dividing counts by that number would not give the probability of a historical route.

## Allowing multiple laps

[An additional experiment](revisits/README.md) scores every transition and permits revisits. Its independent programs agree on the margin under all three transcriptions. The model is different, so the scores are shown separately.

## How to reproduce

Run in this folder using Python 3.10 or later and a C++17 compiler. No network downloads or Python packages are needed.

```sh
python3 -B -m unittest -v
python3 -B order.py
python3 -B locality.py
cd replication
c++ -std=c++17 -O3 count.cpp -o count
./count > rerun.json
cmp result.json rerun.json
python3 -B verify.py
```

[order.py](order.py) enumerates each possible cut and orientation of every informative row. Each combination defines precedence constraints. Counting linear extensions by remaining labels counts each compatible circle once, since the circle determines every cut. The adjacency counts sum to 19 times the circle count. [locality.py](locality.py) adds the difference of endpoint positions and one circumference if a row wraps, then subtracts its number of steps. A second algorithm in [count.cpp](replication/count.cpp) inserts each label into every possible gap, pruning invalid partial orders. [verify.py](replication/verify.py) checks the main counts by an independent placement argument. Tests compare small cases against brute force and compare the complete score distributions of the two algorithms for the displayed directions, with and without two-label costs, and for the restoration of 16.

**Sources.** Brent Davis and Miguel Valério, [“Names and Designations of People in Linear A”](https://www.academia.edu/44643375/2020_Names_and_designations_of_people_in_Linear_A_A_contextual_study_of_tablets_HT_85_and_117), NEŌTEROS, Aegaeum 44 (2020), pp. 23–31, especially pp. 27–30, Tables 5–9 and notes 17–21. Louis Godart and Jean-Pierre Olivier, [Recueil des inscriptions en linéaire A, vol. I](https://lineara.xyz/papers/GORILA-Vol1.pdf) (1976). The evidence package contains numerical constraints and calculations only.
