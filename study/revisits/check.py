"""Verify exact minima using a direct walk and exhaustive small controls."""
import csv
import itertools
import json
import random
import subprocess
from pathlib import Path

from prepare import cases, faces, reversible, versions


def parse(raw):
    results = {}
    for line in raw.splitlines():
        name, score, count, nodes, *rings = line.split()
        assert name not in results
        results[name] = {
            "cost": int(score), "count": int(count), "nodes": int(nodes),
            "rings": [list(map(int, ring.split(","))) for ring in rings],
        }
    return results


def walk(ring, row):
    """Count skipped items directly, with no algebra or graph reduction."""
    total = 0
    pos = ring.index(row[0])
    for target in row[1:]:
        moved = 0
        while ring[pos] != target:
            moved += 1
            pos = (pos + 1) % len(ring)
        total += max(0, moved - 1)
    return total


def exhaustive(exclude=False):
    rng = random.Random(87654)
    lines, answers = [], {}
    for n in range(3 if exclude else 2, 9):
        for trial in range(32):
            m = rng.randint(1, 4 * n)
            arcs = [tuple(rng.choices(range(1, n + 1), k=2)) for _ in range(m)]
            if trial == 0:
                arcs = [(n, n)]
            if trial == 1:
                arcs = [(1, n), (n, 1)]
            name = f"{n}-{trial}"
            flat = itertools.chain.from_iterable(arcs)
            lines.append(" ".join(map(str, (name, n, len(arcs), *flat))))
            low, best = float("inf"), []
            for tail in itertools.permutations(range(2, n + 1)):
                ring = (1,) + tail
                if exclude and ring == tuple(range(1, n + 1)):
                    continue
                cost = sum(walk(ring, row) for row in arcs)
                if cost < low:
                    low, best = cost, []
                if cost == low:
                    best.append(list(ring))
            answers[name] = (low, best)
    args = ["./direct"] + (["--exclude-natural"] if exclude else [])
    result = subprocess.run(
        args, input="\n".join(lines) + "\n", text=True, capture_output=True, check=True
    )
    results = parse(result.stdout)
    assert set(results) == set(answers)
    for name, data in results.items():
        low, best = answers[name]
        assert (data["cost"], data["count"], data["rings"]) == (low, len(best), best)
    print(f"Matched all minima, counts and rings on {len(answers)} controls, exclude={exclude}")


natural = list(range(1, 20))


def verify(rows, result):
    result["natural_cost"] = sum(walk(natural, row) for row in rows.values())
    result["natural_optimal"] = natural in result["rings"]
    assert len({tuple(ring) for ring in result["rings"]}) == result["count"]
    for ring in result["rings"]:
        assert ring[0] == 1 and sorted(ring) == natural
        assert sum(walk(ring, row) for row in rows.values()) == result["cost"]


def summarize():
    results = parse(Path("solutions.txt").read_text())
    assert results.keys() == cases.keys()
    for name, rows in cases.items():
        data = results[name]
        data["reversed_pairs"] = [k for k in reversible if rows[k] != faces[k]]
        verify(rows, data)
    Path("verified.json").write_text(json.dumps(results, indent=1) + "\n")

    runners = parse(Path("runnerup.txt").read_text())
    assert len(runners) == 3
    for name, data in runners.items():
        verify(cases[name], data)
        assert data["cost"] > results[name]["cost"] and not data["natural_optimal"]
        print(name, "runner-up gap", data["cost"] - results[name]["cost"])

    leaveout = parse(Path("leave1.out").read_text())
    assert len(leaveout) == 42
    with open("sensitivity.csv", "w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(["variant", "omitted_face", "natural_cost", "minimum", "n_minima",
                         "excess", "natural_optimal"])
        for name, data in leaveout.items():
            version, omit = name.split("-")
            rows = {k: v for k, v in cases[version + "-0"].items() if k != omit}
            verify(rows, data)
            writer.writerow([version, omit, data["natural_cost"], data["cost"], data["count"],
                             data["natural_cost"] - data["cost"], data["natural_optimal"]])

    for version in versions:
        subset = {k: v for k, v in results.items() if k.startswith(version)}
        low = min(v["cost"] for v in subset.values())
        optimal = {k: v for k, v in subset.items() if v["cost"] == low}
        rings = {tuple(r) for data in optimal.values() for r in data["rings"]}
        arcs = [set(zip(r, r[1:] + r[:1])) for r in rings]
        print(version, "best", low, "joint minima", len(rings))
        print("masks and counts", [(k, v["count"]) for k, v in optimal.items()])
        print("common adjacencies", sorted(set.intersection(*arcs)))
        print("natural optimal pair settings", sum(v["natural_optimal"] for v in subset.values()))
        print("natural optimal omissions", sum(
            v["natural_optimal"] for k, v in leaveout.items() if k.startswith(version)
        ))


if __name__ == "__main__":
    summarize()
    exhaustive()
    exhaustive(exclude=True)
