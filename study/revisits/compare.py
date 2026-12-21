"""Check the three readings and all 16 direction settings using a separate subset recurrence."""
import json
from pathlib import Path
from subprocess import run
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from order import FACES

def input_rows(version, variant):
    rows = FACES.copy()
    if version != "edited":
        rows['HT122a'] = (3,4,6,13,16,14,19,15,19,1)
        rows['HT10a'] = (7,3,3,1,9) if version == "restored" else (3,7,3,1,9)
    reverse = {'HT13','HT10a','HT6b'}
    for i, face in enumerate(('HT7a','HT49a','HT122b','PH31a')):
        if (variant >> i) & 1:
            reverse.add(face)
    for f in reverse:
        rows[f] = rows[f][::-1]
    return rows

def query(rows):
    edges = [(a,b) for r in rows.values() for a,b in zip(r,r[1:]) if a != b]
    return "19 " + str(len(edges)) + " " + " ".join(f"{a} {b}" for a,b in edges) + "\n"

def main():
    data = json.loads(Path("verified.json").read_text())
    jobs = [(v,i) for v in ('edited','restored','alternative') for i in range(16)]
    task = ''.join(query(input_rows(v,i)) for v,i in jobs)
    raw = run(['./laps'], input=task, text=True, capture_output=True, check=True)
    answers = raw.stdout.splitlines()
    assert len(answers) == len(jobs)
    for (v,i), line in zip(jobs,answers):
        original, best, count, *ring = map(int,line.split())
        ref = data[f"{v}-{i}"]
        assert best == ref['cost'] and count == len(ref['rings']) and ring in ref['rings']
        if not i:
            assert original == best and count == 1
    print("Verified all 48 direction and transcription choices with the subset recurrence.")

if __name__ == '__main__':
    main()
