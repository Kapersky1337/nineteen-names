"""Small exact oracles, disjoint code paths and artifact consistency."""
from itertools import permutations
from pathlib import Path
import json
import unittest
from order import FACES, ALL, fits, orders, evaluate, reduce_row
from locality import evaluate as cost_stats, fixed, cut_count

class Proof(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=json.loads(Path('results.json').read_text())
        cls.b=json.loads(Path('locality.json').read_text())
        cls.c=json.loads(Path('replication/result.json').read_text())
    def test_small(self):
        for rows in [
            {'HT85a':(1,2,3,4),'B':(2,4,5,6)},
            {'HT85a':(1,2,3,4),'B':(2,4,5,6),'C':(7,3,6,1)},
            {'HT85a':(1,2,3,4),'B':(2,4,1,3)},
            {'HT85a':(1,4,5,2),'B':(6,4,3,1,5),'C':(7,6,2,1)}
        ]:
            def oracle(seq,row):
                indices=[seq.index(x) for x in row]
                return any(sum(((b-a)*d)%7 for a,b in zip(indices,indices[1:])) < 7
                           for d in (1,-1))
            seqs=[(1,)+p for p in permutations(range(2,8))
                  if p[0]<p[-1] and all(oracle((1,)+p,row) for row in rows.values())]
            x=orders(rows,n=7,detail=True)
            self.assertEqual(len(seqs),x['count'])
            for u,v,k in x.get('adjacency',[]):
                self.assertEqual(k,sum(abs(s.index(u)-s.index(v)) in (1,6) for s in seqs))
    def test_duplicate(self):
        self.assertEqual(reduce_row((12,19,12)),(12,19))
        for row in [(3,4,6,13,16,14,19,15,19,1),(3,7,3,1,9),(7,3,3,1,9)]:
            with self.assertRaises(ValueError): reduce_row(row)
    def test_direction(self):
        self.assertTrue(all(fits(ALL,r) for r in FACES.values()))
        a=self.a['scenarios']
        self.assertEqual(a['read_ARU']['count'],0)
        self.assertEqual(a['fixed_directions']['min_shared_edges'],0)
        self.assertEqual(a['fixed_directions']['forced'],[])
        for c in ['all','fixed_directions']:
            w=a[c]['alternative']
            self.assertFalse(any(abs(x-y) in (1,18) for x,y in zip(w,w[1:]+w[:1])))
        self.assertFalse(fits(ALL,(3,4,6,13,16,14,15,19,1)))
    def test_rerun(self):
        self.assertEqual(self.a,json.loads(json.dumps(evaluate())))
        for k,rows,minimum in [('all',fixed,2),('no_pairs',fixed,3),
                               ('with16',dict(fixed,HT122a=(3,4,6,13,16,14,15,19,1)),2)]:
            self.assertEqual(self.b[k],json.loads(json.dumps(cost_stats(rows,minimum))))
        self.assertEqual(cut_count(dict(list(FACES.items())[:6])),1)
    def test_replication(self):
        for k,mode,n in [('establish','per_face_direction','first_six'),('all','per_face_direction','all_fourteen'),
                         ('train_directions','fixed_direction','first_six'),('fixed_directions','fixed_direction','all_fourteen')]:
            self.assertEqual(self.a['scenarios'][k]['count'],self.c[mode][n])
        for k,source,mode in [('all','locality_all','all_pairs'),('no_pairs','locality_all','omit_two_word_rows'),
                              ('with16','reinserted_16_fixed_all','all_pairs')]:
            self.assertEqual(self.b[k]['histogram'],self.c[source][mode]['histogram_nonzero'])
    def test_skip_witness(self):
        w=self.c['inferred_all']['all_pairs']['minima_first_32'][0]
        self.assertTrue(all(fits(w,r) for r in FACES.values()))
        def cost(ring,row):
            return min(sum((d*(ring.index(v)-ring.index(u)))%19-1 for u,v in zip(row,row[1:])) for d in (1,-1))
        self.assertEqual(sum(cost(w,r) for r in FACES.values() if r[0]!=r[-1]),33)
        self.assertEqual(sum(cost(ALL,r) for r in FACES.values() if r[0]!=r[-1]),41)

if __name__=='__main__': unittest.main()
