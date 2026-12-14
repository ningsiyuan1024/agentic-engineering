"""Exact sensitivity analysis over the existing anonymous evaluations."""
import csv
import json
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASE = ROOT / 'cases/ailoy-575-577'


def load():
    key = json.loads((CASE / 'key.json').read_text())
    with (CASE / 'scores.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(key) == 9 and set(key) == {r['id'] for r in rows}
    out = {}
    for row in rows:
        scores = [[int(x) for x in row[k]] for k in ('spec', 'standards')]
        assert all(len(v) == 5 and max(v) <= 5 for v in scores)
        out[row['id']] = dict(author=key[row['id']], scores=scores)
    return out


def grid():
    for cuts in combinations(range(1, 25), 4):
        yield tuple(b-a-1 for a, b in zip((0, *cuts), (*cuts, 25)))


def analyze(rows):
    for task in ('575', '576', '577'):
        candidates = {k: list(map(sum, zip(*v['scores'])))
                      for k, v in rows.items() if k.startswith(task)}
        assert len(candidates) == 3
        def score(w):
            return {k: sum(a*b for a, b in zip(w, v)) / 2 for k, v in candidates.items()}
        base = score((7, 5, 3, 3, 2))
        leader = max(base, key=base.get)
        wins = ties = losses = 0
        for weights in grid():
            s = score(weights)
            delta = s[leader] - max(v for k, v in s.items() if k != leader)
            wins += delta > 0
            ties += delta == 0
            losses += delta < 0
        yield task, base, (wins, ties, losses)


if __name__ == '__main__':
    rows = load()
    for result in analyze(rows):
        print(*result)
    target = ROOT / 'atlas/scores.js'
    content = 'const patches = ' + json.dumps(rows, indent=2) + ';\n'
    if '--check' in __import__('sys').argv:
        if target.read_text() != content:
            raise SystemExit('Refresh scores with python3 atlas/measure.py')
    else:
        target.write_text(content)


def compare(rows, left, right):
    from collections import Counter
    def totals(k):
        return list(map(sum, zip(*rows[k]['scores'])))
    delta = [a-b for a, b in zip(totals(left), totals(right))]
    outcomes = Counter()
    for w in grid():
        d = sum(a*b for a, b in zip(delta, w))
        outcomes['win' if d > 0 else 'loss' if d < 0 else 'tie'] += 1
    return outcomes


if __name__ == '__main__':
    print('577B vs 577C', dict(compare(rows, '577B', '577C')))
