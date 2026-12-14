"""Offline, advisory allocation of *additional* reviews. Standard library only."""
import argparse
from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass
from hashlib import sha256
import json
from math import isfinite
import sys


def token(seed, key):
    return sha256(f"{seed}|{key}".encode()).hexdigest()


@dataclass(frozen=True)
class Run:
    id: str
    model: str
    cost: float
    calls: int

    def __post_init__(self):
        if not all(isinstance(x, str) and x.strip() for x in (self.id, self.model)):
            raise ValueError("Need a revision-specific id and model profile")
        if type(self.cost) not in (int, float) or not isfinite(self.cost) or self.cost < 0:
            raise ValueError("Invalid cost")
        if type(self.calls) is not int or self.calls < 0:
            raise ValueError("Invalid call count")


def midrank(costs, value):
    return (bisect_left(costs,value)+bisect_right(costs,value))/(2*len(costs))


class Profile:
    """Empirical failure frequencies. Equal cost ties receive the same midrank."""
    def __init__(self, pairs):
        self.costs = sorted(cost for cost, failed in pairs)
        self.base = sum(failed for _, failed in pairs)/len(pairs)
        self.bins = [[] for _ in range(5)]
        for cost, failed in pairs:
            self.bins[self.bucket(cost)].append(failed)

    def rank(self, cost):
        return midrank(self.costs, cost)

    def bucket(self, cost):
        return min(4, int(5*self.rank(cost)))

    def estimate(self, cost):
        observed = self.bins[self.bucket(cost)]
        return (sum(observed)+20*self.base)/(len(observed)+20)


def fit(history):
    groups = defaultdict(list)
    for run, failed in history:
        if type(failed) is not bool:
            raise ValueError("Historical failed labels must be booleans")
        groups[run.model].append((run.cost, failed))
    return {name: Profile(pairs) for name,pairs in groups.items()}


def describe(run, profiles):
    p = profiles.get(run.model)
    if p is None or len(p.costs) < 50:
        raise ValueError(f"Insufficient history for {run.model}. Use manual allocation.")
    return dict(id=run.id, calls=run.calls, cost=run.cost, model_rate=p.base,
                percentile=p.rank(run.cost), risk=p.estimate(run.cost))


def select(scored, slots, method="percentile", seed="0", audit=False):
    if not 0 <= slots <= len(scored):
        raise ValueError("Invalid slot count")
    if len({r["id"] for r in scored}) != len(scored):
        raise ValueError("Duplicate run id")
    ordered = sorted(scored, key=lambda r: (-r[method],token(seed,r["id"])))
    review = {r['id']: 'priority' for r in ordered[:slots]}
    if audit and slots and slots < len(scored):
        # One extra slot is reassigned *within* the cap on designated batches.
        del review[ordered[slots-1]["id"]]
        chosen = min(ordered[slots-1:], key=lambda r: token("audit:"+seed,r["id"]))
        review[chosen["id"]] = "audit"
    return review


def plan(history, queue, slots, seed, audit):
    old = [Run(**r) for r in history]
    current = [Run(**r) for r in queue]
    if len({r.id for r in old+current}) != len(old)+len(current):
        raise ValueError("Duplicate or previously labeled candidate")
    profiles = defaultdict(list)
    for r in old:
        profiles[r.model].append(r.cost)
    scored = []
    for r in current:
        costs = profiles[r.model]
        if len(costs) < 50:
            raise ValueError(f"Insufficient history for {r.model}. Use manual allocation.")
        scored.append(dict(id=r.id, percentile=midrank(sorted(costs),r.cost)))
    selected = select(scored,slots,seed=seed,audit=audit)
    return [dict(**r, extra_review=selected.get(r["id"],"standard_only")) for r in scored]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--slots",type=int,required=True)
    parser.add_argument("--batch-id",required=True)
    parser.add_argument("--audit",action="store_true")
    args = parser.parse_args()
    inputs = json.load(sys.stdin)
    json.dump(plan(inputs["history"],inputs["queue"],args.slots,args.batch_id,args.audit),
              sys.stdout,indent=2)
    print()
