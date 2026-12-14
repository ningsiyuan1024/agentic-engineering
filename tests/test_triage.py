import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"studies/03-triage"))
from triage import Run, describe, fit, midrank, plan, select
from replay import crossfit, FOLDS


def history():
    return [dict(id=f"{m}-{i}", model=m, calls=2, cost=i*scale)
            for m,scale in [('low',1),('high',100)] for i in range(50)]


class Triage(unittest.TestCase):
    def setUp(self):
        self.queue = [dict(id="a",model="low",cost=45,calls=2),
                      dict(id="b",model="high",cost=200,calls=2)]

    def test_ranks(self):
        self.assertEqual(midrank([1,2,2,3],2),.5)
        self.assertEqual(midrank([1,2],0),0)
        self.assertEqual(midrank([1,2],3),1)

    def test_lower_cost_can_be_more_unusual(self):
        choices = plan(history(), self.queue, 1, "a", False)
        self.assertEqual([r['extra_review'] for r in choices], ['priority','standard_only'])
        profile = fit([(Run(**r),False) for r in history()])
        self.assertEqual(choices[0]['percentile'],describe(Run(**self.queue[0]),profile)['percentile'])

    def test_audit_within_cap(self):
        scored = [dict(id=str(i),percentile=i/10) for i in range(10)]
        for k in range(11):
            selected = select(scored,k,audit=True)
            self.assertEqual(len(selected),k)
            self.assertEqual(selected,select(scored[::-1],k,audit=True))
        self.assertEqual(select(scored,2,audit=True)['9'],'priority')

    def test_cold_start_and_bad_input(self):
        with self.assertRaises(ValueError):
            plan([],self.queue,1,"a",False)
        with self.assertRaises(ValueError):
            plan(history(),self.queue*2,1,"a",False)
        with self.assertRaises(ValueError):
            plan(history(),self.queue,3,"a",False)
        with self.assertRaises(ValueError):
            Run('id','profile',float('nan'),1)
        with self.assertRaises(TypeError):
            Run(**self.queue[0], resolved=True)

    def test_no_held_out_label_leakage(self):
        # Flip all labels in one group. Its own rankings must be unchanged.
        rows = {'m':{}}
        for fold in FOLDS:
            for name in sorted(fold):
                for i in range(10):
                    key = f'{name}-{i}'
                    rows['m'][key] = (Run(key,'m',i,1),False)
        before = crossfit(rows)
        keys = [k for k in rows['m'] if k.rsplit('-',1)[0] in FOLDS[0]]
        for key in keys:
            rows['m'][key] = (rows['m'][key][0],True)
        after = crossfit(rows)
        for key in keys:
            self.assertEqual(before['m',key],after['m',key])
        self.assertNotEqual(before,after)
