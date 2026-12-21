"""Rebuild the directed inputs from the 14 transcribed rows."""
import ast
import itertools
import json
import sys
from pathlib import Path


def read_faces(source):
    tree = ast.parse(Path(source).read_text())
    for statement in tree.body:
        if isinstance(statement, ast.Assign) and getattr(
            statement.targets[0], "id", None
        ) == "FACES":
            return ast.literal_eval(statement.value)
    raise ValueError("No FACES literal")


faces = {name: tuple(seq) for name, seq in json.loads(Path("faces.json").read_text()).items()}
reversible = [k for k, v in faces.items() if len(v) == 2]
assert reversible == ["HT7a", "HT49a", "HT122b", "PH31a"]
versions = ["edited", "restored", "alternative"]


def directed(version, mask):
    rows = dict(faces)
    if version != "edited":
        rows["HT122a"] = (3, 4, 6, 13, 16, 14, 19, 15, 19, 1)
        rows["HT10a"] = (7, 3, 3, 1, 9) if version == "restored" else (3, 7, 3, 1, 9)
    reverse = ["HT13", "HT10a", "HT6b"]
    reverse.extend(key for i, key in enumerate(reversible) if (mask >> i) & 1)
    for key in reverse:
        rows[key] = rows[key][::-1]
    return rows


cases = {f"{v}-{m}": directed(v, m) for v in versions for m in range(16)}


def dump(problems, path, n=19):
    with open(path, "w") as output:
        for name, rows in problems.items():
            arcs = [pair for row in rows.values() for pair in zip(row, row[1:])]
            print(name, n, len(arcs), *itertools.chain.from_iterable(arcs), file=output)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        assert read_faces(sys.argv[1]) == faces
    dump(cases, "cases.txt")
    dump({k: v for k, v in cases.items() if k.endswith("-0")}, "fixed.txt")
    dump(
        {
            f"{version}-{omit}": {
                key: row
                for key, row in directed(version, 0).items()
                if key != omit
            }
            for version in versions
            for omit in faces
        },
        "leave1.txt",
    )
    Path("inputs.json").write_text(json.dumps(cases, indent=1) + "\n")
