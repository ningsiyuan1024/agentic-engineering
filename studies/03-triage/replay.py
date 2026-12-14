"""Cross-repository replay. Reads historical outcomes; does not run or generate patches."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import subprocess

from triage import Run, describe, fit, select, token

HERE = Path(__file__).resolve().parent
REV = '40f164d5b8f1d249bf95a6df8b74b577fd8e519d'
PREFIX = '20260217_mini-v2.0.0_'
METHODS = ['calls','call_pct','cost','model_rate','percentile','risk','percentile_audit']


def read(repo):
    def git(*args):
        return subprocess.check_output(['git','-C',repo,*args],text=True)
    folders = sorted(f for f in git('ls-tree','--name-only',REV+':evaluation/verified').splitlines()
                     if f.startswith(PREFIX))
    if len(folders)!=11:
        raise ValueError('Unexpected submission list')
    rows = {}
    for folder in folders:
        path = f'evaluation/verified/{folder}/per_instance_details.json'
        if git('rev-parse',f'{REV}:{path}').strip()!=git('hash-object',path).strip():
            raise ValueError('Unexpected input version: '+path)
        model = folder[len(PREFIX):]
        raw = json.loads((Path(repo)/path).read_text())
        if len(raw)!=500 or (rows and set(raw)!=set(next(iter(rows.values())))):
            raise ValueError('Task mismatch')
        rows[model] = {}
        for key, entry in raw.items():
            if type(entry["resolved"]) is not bool:
                raise ValueError("Missing verdict")
            rows[model][key] = (Run(key,model,entry['cost'],entry['api_calls']),not entry['resolved'])
    return rows


def project(k):
    return k.rsplit('-',1)[0]


# Whole projects kept together. Fold sizes 250, 120, 110 and 20
# make complete ten-task batches without labels shared inside a batch.
FOLDS = [
    {"django__django","pytest-dev__pytest"},
    {"sympy__sympy","sphinx-doc__sphinx","pallets__flask"},
    {"matplotlib__matplotlib","scikit-learn__scikit-learn","astropy__astropy","pydata__xarray"},
    {"pylint-dev__pylint","psf__requests","mwaskom__seaborn"},
]


def crossfit(rows):
    models = sorted(rows)
    tasks = sorted(rows[models[0]])
    scores = {}
    for held in FOLDS:
        train = [rows[m][k] for m in models for k in tasks if project(k) not in held]
        profiles = fit(train)
        call_profiles = fit([(Run(r.id,r.model,r.calls,r.calls),failed) for r,failed in train])
        for k in tasks:
            if project(k) in held:
                for m in models:
                    run = rows[m][k][0]
                    scores[m,k] = describe(run,profiles)
                    scores[m,k]["call_pct"] = call_profiles[m].rank(run.calls)
    return scores


def replay(rows, scores, seed, slots=2, size=10):
    models = sorted(rows)
    tasks = []
    for held in FOLDS:
        keys = [k for k in rows[models[0]] if project(k) in held]
        if len(keys)%size:
            raise ValueError("Batch crosses a holdout boundary")
        tasks.extend(sorted(keys,key=lambda k:token(seed,k)))
    if len(tasks)!=len(set(tasks)) or set(tasks)!=set(rows[models[0]]):
        raise ValueError("Invalid project partition")
    if len(tasks)%size:
        raise ValueError("Expected complete batches")
    totals = Counter()
    by_model = defaultdict(Counter)
    for panel in range(len(models)):
        for start in range(0,len(tasks),size):
            batch = tasks[start:start+size]
            source = {k:models[(panel+start+i)%len(models)] for i,k in enumerate(batch)}
            group = [scores[source[k],k] for k in batch]
            outcomes = {k: rows[source[k]][k][1] for k in batch}
            batch_id = f"{seed}/{panel}/{start}"
            totals.update(runs=size,failed=sum(outcomes.values()),slots=slots)
            for method in METHODS:
                audit = method=='percentile_audit' and (start//size)%5==4
                choice = select(group,slots,'percentile' if method=='percentile_audit' else method,batch_id,audit)
                totals[method] += sum(outcomes[k] for k in choice)
                if method=='percentile':
                    for k in choice:
                        by_model[source[k]].update(selected=1,hits=int(outcomes[k]))
    return dict(totals),dict(by_model)


def evaluate(rows):
    scores = crossfit(rows)
    totals, allocation = replay(rows,scores,'0')
    variations = [replay(rows,scores,str(i))[0] for i in range(30)]
    return dict(revision=REV,primary=totals,allocation=allocation,
                shuffled_means={m:round(sum(v[m] for v in variations)/len(variations),2) for m in METHODS},
                shuffled_ranges={m:[min(v[m] for v in variations),max(v[m] for v in variations)] for m in METHODS},
                budgets={str(k):replay(rows,scores,'0',k)[0] for k in [1,3,5]})


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('repo')
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--demo', action='store_true')
    args=parser.parse_args()
    if args.demo:
        from dataclasses import asdict
        rows = read(args.repo)
        keys = sorted((k for k in next(iter(rows.values())) if project(k) in FOLDS[0]),
                      key=lambda k: token('0',k))[:10]
        models = sorted(rows)
        history = [dict(asdict(r),id=f"{m}/{k}") for m in models for k,(r,_) in rows[m].items()
                   if project(k) not in FOLDS[0]]
        queue = [asdict(rows[models[i]][k][0]) for i,k in enumerate(keys)]
        print(json.dumps(dict(history=history,queue=queue)))
        raise SystemExit
    result=evaluate(read(args.repo))
    snapshot=HERE/'results.json'
    if args.write:
        snapshot.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    elif result!=json.loads(snapshot.read_text()):
        raise SystemExit('Snapshot mismatch')
    print(result)
