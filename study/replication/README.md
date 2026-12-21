# What makes the proposed Linear A circle unique?

Zeel Patel · Independent enumeration of the 19 labels at Haghia Triada

The answer turns on two choices. Should the two faces of HT 85 point in the same direction? And can a list containing only two labels tell us which way to go?

Using the directions shown in [Davis and Valério’s Table 8](https://www.academia.edu/figures/9111557/table-8-faces-containing-two-or-more-of-the-words-in-faces), **2,317,926 circles** fit all 14 edited lists. One of those circles skips the fewest labels. It is the published order, 1 through 19. Allow each face to choose its direction and **68 circles** score better. But the winner now requires reading the two faces of HT 85 in opposite directions. The authors’ proposed movement from one group to the next on that tablet gives us a reason to test that choice.

## A tie you can check by hand

Keep labels 1 through 13 in order, with gaps allowed. Choose the shorter arc for two-label lists and infer each longer list’s direction. Of the 681 circles left, two tie for best. **Just swap the last two labels, A-RU and KU-PA₃-NU.**

| Row | 1 through 19 | 1 through 17, then 19, 18 |
|---|---:|---:|
| HT 9a, ending at 18 | 0 skips | 1 skip |
| PH(?) 31a, from 12 to 19 | 6 skips | 5 skips |
| All other rows combined | 35 skips | 35 skips |
| Total | **41** | **41** |

HT 49a links 18 to 19. They remain adjacent in both orders, provided this two-label row can change direction. Force that row forward and the swapped order incurs 17 skips there alone. Remove all two-label rows from the score instead and the published order wins the joined HT 85 test by one skip.

## Results across assumptions

Each row below uses all 14 edited lists. A cell such as 41 × 3 means three circles achieve a minimum of 41. Two-label rows affect cost but never the number of admissible circles. The HT 85 conditions constrain which circles qualify. Costs remain per face, with no extra step linking the end of HT 85a to the start of HT 85b.

| Direction rule | Circles | Minimum × count | Next cost × count | Minimum without two-label rows × count |
|---|---:|---:|---:|---:|
| As displayed | 2,317,926 | 41 × 1 | 44 × 1 | 32 × 7 |
| As displayed except shorter arcs for two labels | 2,317,926 | 41 × 3 | 42 × 4 | 32 × 7 |
| Inferred per face | 4,675,890 | 33 × 1 | 34 × 2 | 30 × 6 |
| Inferred, same direction on both faces of HT 85 | 3,684,288 | 41 × 3 | 42 × 4 | 32 × 7 |
| Inferred, HT 85a then HT 85b in one sequence | 681 | 41 × 2 | 42 × 2 | 32 × 1 |

The unconstrained direction winner is `1 2 3 4 5 6 7 8 13 14 15 16 17 18 19 12 11 10 9`. Relative to the published order, HT 85b costs 13 more. HT 10a saves 10, HT 6b saves 5 and PH(?) 31a saves 6. The remaining ten lists have equal costs. The published order ties for positions 69–96 at 41 skips. Without two-label costs it ties for positions 21–53 at 32.

With the displayed directions, the first six rows alone admit 8,953,560 circles and pick the published order uniquely at 10 skips. Letting the faces choose directions admits 18,044,208 circles before applying rows 7–14. With directions fixed again, imposing 1 through 13 in order reduces both the six-row and fourteen-row counts to 680. Requiring that block to be contiguous leaves 10. Also requiring 14 through 18 contiguous leaves one. The later eight rows remove no additional candidates under any of these three restrictions.

## Evidence and assumptions

See [Davis and Valério (2020), pp. 27–30, Tables 6–8 and notes 17–18](https://doi.org/10.2307/j.ctv1q26kwq.9) and the [author copy](https://www.academia.edu/44643375/2020_Names_and_designations_of_people_in_Linear_A_A_contextual_study_of_tablets_HT_85_and_117). The sequences in each source file follow tablet reading order, so rows 9–11 run backwards in the displayed-direction test. We accept the authors’ proposed label correspondences and 55 retained occurrences out of 58. This analysis adds a locality score as a way to distinguish compatible circles. The score measures omitted positions in a proposed list. It cannot measure travel distance, translate words or establish what a scribe intended. These lists were available when the order was proposed. Counts quantify ambiguity under stated assumptions, without a probability model or a test of statistical significance.

- A row moves in one direction, skipping any number of labels, for less than one lap. It may cross the boundary between 19 and 1 in the published order. A repeated first label is allowed at the very end. Forbidding even that return would prevent HT 93a and HT 3 from fitting any circle.
- Each step between successive retained labels costs its directed distance around the circle minus one. There is no cost to close an open row. HT 93a (2–1–2) and HT 3 (12–19–12) each contribute a constant 17, subtracted throughout. Longer lists with three or more distinct labels have at most one compatible direction per oriented circle. A two-label list always fits both ways.
- Rows 2, 6, 8 and 12 are the two-label lists. Across all 16 ways to set their directions, with longer rows fixed, the published order minimizes cost in just two cases. These are the displayed directions and a reversal of row 8 alone.
- One editorial change matters. [GORILA I, p. 207](https://lineara.xyz/papers/GORILA-Vol1.pdf#page=243) places label 16 between 13 and 14 on HT 122a. Restore only that label, still omitting the earlier 19 there and the interlinear 3 on HT 10a. Under fixed directions, 21,096 circles fit and the published circle no longer qualifies. The sole 70-skip optimum is `1–13 16 17 18 14 15 19`. Costs now refer to a different set of entries. Reinstating all three exceptions would violate the rule against internal repeats.

## Reproduce

Use a C++17 compiler and Python 3.8 or later. No downloads or packages are needed. Leave assertions enabled.

```sh
c++ -std=c++17 -O3 -Wall -Wextra -pedantic count.cpp -o count
./count > rerun.json
cmp result.json rerun.json
python3 -B verify.py
```

**Exhaustive enumeration.** Fix label 1 first and orient the circle so the first row runs forward. This counts rotations and reflections once. Starting with 1 through 7, insert each other label into every available circular gap in a fixed label order. Removing those labels in reverse order recovers the unique branch for every complete circle. A projected row of at least three distinct labels fits clockwise precisely when its positions have one descent including the last-to-first comparison. The reverse test uses one ascent. Removing unplaced labels preserves any compatible orientation, so an impossible partial row safely prunes the branch.

**Independent check.** The Python script builds a scaffold from rows 1 and 4. Label 7 has five possible placements among 13, 14, 15 and 19 after 6. Distributing the ordered labels 16–18 through compatible gaps produces 1,045 fixed or 1,053 free scaffolds. Each has 14 gaps and admits 8,568 ways per orientation to place the five labels 8–12, using combinations with repetition. Rows 9 and 10 restrict the gaps for 8 and 9. For fixed directions, row 11 rules out placements with 2 between 10 and 11 clockwise. The script counts those placements algebraically, then checks the saved histograms, ranks and example circles by direct modular distances.

**Reading the JSON.** In `exact_9_10_11_mask`, bits 0, 1 and 2 of each array index mark the satisfied rows 9, 10 and 11. Index 7 means all three. `histogram_nonzero` maps each attained skip count to its frequency. `paper_cost` is null if the published circle fails a constraint. `minima_first_32` contains every minimizer in the reported histograms.
