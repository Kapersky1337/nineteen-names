"""Independent counts by stars and bars, plus witness and histogram checks."""

import json
from itertools import combinations_with_replacement
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAPER = tuple(range(1, 20))
ROWS = (
    tuple(range(1, 8)),
    (7, 8),
    tuple(range(8, 14)),
    (3, 4, 6, 13, 14, 15, 19, 1),
    (14, 15, 16, 17, 18),
    (18, 19),
    (2, 1, 2),
    (3, 7),
    (8, 6, 5, 4),
    (7, 3, 1, 9),
    (11, 10, 2),
    (12, 19),
    (12, 19, 12),
    (14, 15, 16, 17),
)


def gaps(order, a, b):
    """Positions of the gaps encountered clockwise from label a to b."""
    start = order.index(a)
    steps = (order.index(b) - start) % len(order)
    return [(start + j) % len(order) for j in range(steps)]


def base_orders():
    # Row 4 adds 13,14,15,19 after 6 and before 1. Label 7 has five slots.
    for j in range(5):
        scaffold = [1, 2, 3, 4, 5, 6, 13, 14, 15, 19]
        scaffold.insert(6 + j, 7)
        for direct in (True, False):
            chain = [16, 17, 18] if direct else [18, 17, 16]
            slots = gaps(scaffold, 15, 14) if direct else gaps(scaffold, 14, 15)
            for choice in combinations_with_replacement(slots, 3):
                order = []
                for i, label in enumerate(scaffold):
                    order.append(label)
                    order.extend(x for x, gap in zip(chain, choice) if gap == i)
                k = order.index(13)
                yield direct, order[k:] + order[:k]


def analytical():
    # For each base, five ordered symbols can fill 14 gaps with repetitions.
    free = fixed = free_all = fixed_all = common = joined = joined_fixed = 0
    for direct, order in base_orders():
        free += 2 * comb(18, 5)
        fixed += direct * comb(18, 5)
        p = order.index(2)
        # Row 9 forces 8 between 6 and 4. Row 10 forces 9 between 7 and 1.
        for i in gaps(order, 6, 4):
            for j in gaps(order, 7, 1):
                if i <= j:
                    # 8..12 forward. Place 10,11,12 after 9 allowing shared slots.
                    ways = comb(16 - j, 3)
                    free_all += ways
                    common += ways
                    # A single 1..13 sequence forces 8..12 to lie after 7,
                    # before 13 and only admits bases with 7 before 13.
                    if order.index(1) < order.index(7) <= i:
                        joined += ways
                        if direct:
                            joined_fixed += ways
                    # Row 11 fixed reverse requires 2,10,11 in cyclic order.
                    # Exclude placements straddling 2 between 10 and 11.
                    bad = max(0, p - j) * comb(15 - p, 2)
                    if direct:
                        fixed_all += ways - bad
                if j <= i:
                    # 12..8 forward. Reverse orientation of the five new labels.
                    free_all += comb(j + 3, 3)
    assert free == (4 * (comb(12, 3) + 1) + comb(11, 3) + 4) * 2 * comb(18, 5)
    assert fixed == (4 * comb(12, 3) + comb(11, 3)) * comb(18, 5)
    return free, fixed, free_all, fixed_all, common, joined, joined_fixed


def score(order, model, drop=False):
    """Test with direct modular distances, independently of descent counting."""
    assert sorted(order) == list(PAPER) and order[0] == 1
    if model == "inferred_joined_ht85":
        assert tuple(x for x in order if x <= 13) == PAPER[:13]
    parts = []
    for idx, row in enumerate(ROWS, 1):
        if model == "locality_first_six" and idx > 6:
            break
        if model == "reinserted_16_fixed_all" and idx == 4:
            row = (3, 4, 6, 13, 16, 14, 15, 19, 1)
        signs = [-1 if 9 <= idx <= 11 else 1]
        if model.startswith("inferred_") or (model == "shorter_arc" and len(row) == 2):
            signs = [1, -1]
        if model == "inferred_same_ht85_direction" and idx in (1, 3):
            signs = [1]
        distances = [
            sum(
                (s * (order.index(b) - order.index(a))) % 19
                for a, b in zip(row, row[1:])
            )
            for s in signs
        ]
        best = min(distances)
        if idx in (7, 13):
            assert best == 19
            parts.append(0)
        else:
            assert best < 19, (order, idx, best)
            parts.append(0 if drop and len(row) == 2 else best - len(row) + 1)
    return parts


def check_histogram(model, drop, r):
    hist = {int(k): v for k, v in r["histogram_nonzero"].items()}
    assert sum(hist.values()) == r["n"]
    first, second = sorted(hist)[:2]
    assert first == r["min"] and hist[first] == r["minimizers"]
    assert (
        second == r["second_distinct_cost"]
        and hist[second] == r["second_distinct_count"]
    )
    assert len(set(map(tuple, r["minima_first_32"]))) == min(32, hist[first])
    for order in r["minima_first_32"]:
        assert sum(score(order, model, drop)) == first
    for prefix in ["best_nonpaper", "second_distinct"]:
        assert sum(score(r[prefix + "_order"], model, drop)) == r[prefix + "_cost"]
    if r["paper_cost"] is not None:
        value = sum(score(PAPER, model, drop))
        assert value == r["paper_cost"]
        assert r["better"] == sum(v for k, v in hist.items() if k < value)
        assert r["tied_including_paper"] == hist[value]
    else:
        assert model == "reinserted_16_fixed_all"


def main():
    r = json.loads((ROOT / "result.json").read_text())
    free, fixed, a, b, common, joined, joined_fixed = analytical()
    assert common == r["inferred_same_ht85_direction"]["all_pairs"]["n"]
    assert joined == r["inferred_joined_ht85"]["all_pairs"]["n"]
    assert joined_fixed == r["locality_all"]["ordered_1_13"]
    assert (free, fixed) == (
        r["per_face_direction"]["first_six"],
        r["fixed_direction"]["first_six"],
    )
    assert (a, b) == (
        r["per_face_direction"]["all_fourteen"],
        r["fixed_direction"]["all_fourteen"],
    )
    print(f"Independent counts. Free {free:,} → {a:,}. Fixed {fixed:,} → {b:,}.")
    for model in [
        "locality_first_six",
        "locality_all",
        "inferred_all",
        "inferred_same_ht85_direction",
        "inferred_joined_ht85",
        "reinserted_16_fixed_all",
    ]:
        for drop, key in enumerate(["all_pairs", "omit_two_word_rows"]):
            check_histogram(model, drop, r[model][key])
    check_histogram("shorter_arc", False, r["pair_sensitivity"]["shorter_arc"])
    assert score(PAPER, "locality_all") == r["paper_cost_by_row"]
    best = r["inferred_all"]["all_pairs"]["minima_first_32"][0]
    print("Published order, cost per row", score(PAPER, "inferred_all"))
    print("Free optimum, cost per row", score(best, "inferred_all"))
    print("Histogram totals, ranks and reported examples verified.")


if __name__ == "__main__":
    main()
