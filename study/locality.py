"""Cost distribution and hypotheses that make an order identifiable.

Use displayed directions. Each skipped position on an arc between adjacent
observations adds one. This is a modeling choice, not a statement about travel.
"""
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path
from order import ALL, FACES, TRAIN, readings
import json

fixed={k:r[::-1] if k in ('HT13','HT10a','HT6b') else r for k,r in FACES.items()}


def evaluate(rows, minimum=2):
    # Endpoint returns have the same cost in every order and are excluded.
    rows={k:r for k,r in rows.items() if r[0]!=r[-1]}
    cuts=[readings(r,both=False) for r in rows.values() if len(r)>2]
    weight=Counter()
    base=0
    selected=[r for r in rows.values() if len(r)>=minimum]
    for r in selected:
        # Absolute positions telescope over a one-lap traversal.
        weight[r[0]]-=1
        weight[r[-1]]+=1
        base-=len(r)-1
    def cost(perm):
        return sum((perm.index(b)-perm.index(a))%19-1
                   for r in selected for a,b in zip(r,r[1:]))
    paper=cost(ALL) if all(tuple(sorted(r)) in readings(r,both=False) for r in selected) else None
    histogram=Counter()
    blocks=Counter()
    best=None
    for choice in product(*cuts):
        deps=[0]*20
        for seq in choice:
            for u,v in zip(seq,seq[1:]):
                deps[v]|=1<<(u-1)
        def moves(left):
            m=left
            while m:
                bit=m&-m
                label=bit.bit_length()
                if not deps[label]&left: yield label,bit
                m-=bit
        @lru_cache(None)
        def suffix(mask):
            if not mask: return ((0,1),)
            pos=19-mask.bit_count()
            total=Counter()
            for v,b in moves(mask):
                # Add one circumference for an observed pair of endpoints
                # whose end has already been placed before its start.
                offset=pos*weight[v]+19*sum(r[0]==v and not mask&(1<<(r[-1]-1))
                                           for r in selected)
                for t,n in suffix(mask^b):
                    total[t+offset]+=n
            return tuple(sorted(total.items()))
        root=(1<<19)-2
        freq=suffix(root)
        if not freq: continue
        for t,n in freq:
            histogram[t+base]+=n
        if best is None or best[0]>freq[0][0]+base:
            left=root
            seq=[1]
            while left:
                pos=len(seq)
                goal=suffix(left)[0][0]
                for v,b in moves(left):
                    options=suffix(left^b)
                    delta=pos*weight[v]+19*sum(r[0]==v and not left&(1<<(r[-1]-1))
                                                for r in selected)
                    if options and options[0][0]+delta==goal:
                        seq.append(v)
                        left^=b
                        break
                else:
                    raise AssertionError('no witness')
            best=(cost(seq),seq)
            assert best[0]==freq[0][0]+base
        @lru_cache(None)
        def count(mask,scenario):
            if not mask: return 1
            position=20-mask.bit_count()
            total=0
            for v,b in moves(mask):
                if scenario=='joined' and 2<=v<=13 and mask & ((1<<(v-1))-1):
                    continue
                if scenario in ('block','double') and position<=13 and position!=v:
                    continue
                if scenario=='double' and 15<=v<=18 and position-v not in [0,1]:
                    continue
                if scenario=='double' and v==19 and 14<position<19:
                    continue
                if scenario=='double' and 14<=v<=18 and mask & ((1<<(v-1))-1)&((1<<18)-(1<<13)):
                    continue
                total+=count(mask^b,scenario)
            return total
        for scenario in ('joined','block','double'):
            blocks[scenario]+=count(root,scenario)
        count.cache_clear()
        suffix.cache_clear()
    return dict(total=sum(histogram.values()),paper_cost=paper,
                strictly_lower=sum(v for k,v in histogram.items() if k<paper) if paper is not None else None,
                ties=histogram[paper] if paper is not None else None,optimum=best,blocks=dict(blocks),
                optimum_count=histogram[best[0]],histogram=dict(sorted(histogram.items())))


def cut_count(rows):
    """Require every written step to cross 19/1 exactly when it does in the proposal."""
    before=[0]*20
    for row in rows.values():
        for a,b in zip(row,row[1:]):
            lower,higher=sorted((a,b))
            before[higher]|=1<<(lower-1)
    @lru_cache(None)
    def ways(mask):
        if not mask: return 1
        return sum(ways(mask ^ (1<<(v-1))) for v in ALL
                   if mask & (1<<(v-1)) and not mask&before[v])
    return ways((1<<19)-2)


if __name__=='__main__':
    out={'all':evaluate(fixed),'no_pairs':evaluate(fixed,3),
         'with16':evaluate(dict(fixed,HT122a=(3,4,6,13,16,14,15,19,1))),
         'declared_crossings':cut_count(TRAIN),
         'drop_one':{face:cut_count({k:r for k,r in TRAIN.items() if k!=face})
                     for face in TRAIN}}
    Path('locality.json').write_text(json.dumps(out,indent=2)+'\n')
    for key,value in out.items():
        print(key,{k:v for k,v in value.items() if k!='histogram'} if isinstance(value,dict) else value)
