"""Find the exact contact weight with the nearest competitor, holding other rows at 1."""
from fractions import Fraction
from pathlib import Path
import json
import subprocess

from prepare import versions, cases, dump
from check import parse, walk, natural


def contact(version, group):
    rows = cases[version + "-0"]
    assert all(walk(natural, rows[key]) == 0 for key in group)
    cost = sum(walk(natural, row) for row in rows.values())
    weight = Fraction(0)
    while True:
        scale = weight.denominator
        problem = {
            f"{name}_{j}": row
            for name, row in rows.items()
            for j in range(weight.numerator if name in group else scale)
        }
        dump({"trial": problem}, "weighted.txt")
        with open("weighted.txt") as data:
            output = subprocess.run(
                ["./direct"], stdin=data, text=True, capture_output=True, check=True
            )
        result = parse(output.stdout)["trial"]
        for ring in result["rings"]:
            assert sum(walk(ring, row) for row in problem.values()) == result["cost"]
        if result["cost"] == scale * cost:
            assert natural in result["rings"]
            return {"threshold": str(weight), "ties": result["count"], "rings": result["rings"]}
        ring = result["rings"][0]
        numerator = cost - sum(walk(ring, rows[k]) for k in rows if k not in group)
        denominator = sum(walk(ring, rows[k]) for k in group)
        new_weight = Fraction(numerator, denominator)
        assert weight < new_weight < 1
        weight = new_weight


if __name__ == "__main__":
    results = {}
    for version in versions:
        for group in [("HT85a", "HT85b"), ("HT85a",), ("HT85b",), ("HT9a",),
                      ("HT9b",), ("HT49a",)]:
            result = contact(version, group)
            label = version + "-" + "+".join(group)
            results[label] = result
            print(label, result["threshold"], result["ties"])
    Path("weights.json").write_text(json.dumps(results, indent=1) + "\n")
