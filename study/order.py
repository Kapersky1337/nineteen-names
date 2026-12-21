"""Exact counts for the circular subsequence interpretation of Table 8."""
from collections import Counter
from functools import lru_cache
from itertools import product
from math import factorial
from pathlib import Path
import json

FACES = {
    "HT85a": (1, 2, 3, 4, 5, 6, 7),
    "HT7a": (7, 8),
    "HT85b": (8, 9, 10, 11, 12, 13),
    "HT122a": (3, 4, 6, 13, 14, 15, 19, 1),
    "HT9a": (14, 15, 16, 17, 18),
    "HT49a": (18, 19),
    "HT93a": (2, 1, 2),
    "HT122b": (3, 7),
    "HT13": (8, 6, 5, 4),
    "HT10a": (7, 3, 1, 9),
    "HT6b": (11, 10, 2),
    "PH31a": (12, 19),
    "HT3": (12, 19, 12),
    "HT9b": (14, 15, 16, 17),
}
NAMES = ['DA-RI-DA','PA₃-NI','U-*325-ZA','DA-SI-*118','KU-ZU-NI',
         'TE-KI','DA-RE','TE-TU','ME-ZA','RA-TI-SE','WA-DU-NI-MI',
         'MA-DI','QA-*310-I','PA-DE','*306-TU','*324-DI-RA',
         'TA-I-*123','A-RU','KU-PA₃-NU']
TRAIN = dict(list(FACES.items())[:6])
ALL = tuple(range(1,20))


def reduce_row(row):
    if len(row)>1 and row[0]==row[-1]:
        row=row[:-1]
    if len(set(row))!=len(row):
        raise ValueError('Internal revisit requires an explicit reading')
    return row


def readings(row, both=True):
    """All distinct appearances across an arbitrary cut at 1."""
    row=reduce_row(row)
    if not row: return ((),)
    starts=[row.index(1)] if 1 in row else range(len(row))
    result=set()
    for i in starts:
        for step in ([1,-1] if both else [1]):
            result.add(tuple(row[(i+k*step)%len(row)] for k in range(len(row))))
    return tuple(sorted(result))


def fits(ring, row):
    pick=set(row)
    return tuple(i for i in ring if i in pick) in readings(row)


def orders(rows, n=19, detail=False, directed=False):
    """Anchor on label 1, choose the direction of HT85a, enumerate row cuts.
    Each total order chooses exactly one cut per row. Count topological sorts
    of each resulting partial order using only its remaining-label mask.
    """
    bits=tuple(1<<i for i in range(n))
    full=(1<<n)-1
    choices=[]
    assert rows['HT85a'][0]==1 and len(rows['HT85a'])>=3
    for name,row in rows.items():
        seq=reduce_row(row)
        if len(seq)<(3 if directed else 4) and name!='HT85a': continue
        choices.append(readings(seq, both=not directed and name!='HT85a'))
    count=0
    adj=Counter()
    witness=None
    graphs=0
    mincost=n+1
    for selections in product(*choices):
        before=[0]*n
        for seq in selections:
            for u,v in zip(seq,seq[1:]):
                before[v-1]|=bits[u-1]
        def moves(mask):
            pending=mask
            while pending:
                b=pending&-pending
                i=b.bit_length()-1
                if not before[i]&mask: yield i
                pending-=b
        @lru_cache(None)
        def ways(mask):
            if mask==0: return 1
            return sum(ways(mask ^ bits[i]) for i in moves(mask))
        first=full-1
        size=ways(first)
        if not size: continue
        count+=size
        graphs+=1
        if not detail: continue
        # For each state, accumulate counts by last chosen vertex. For
        # every possible next vertex, multiply prefixes by valid suffixes.
        states={first:Counter({0:1})}
        for _ in range(n-1):
            nxt={}
            for mask,last in states.items():
                for i in moves(mask):
                    tail=mask ^ bits[i]
                    suffix=ways(tail)
                    if suffix==0: continue
                    for j,prefix in last.items():
                        adj[tuple(sorted((i+1,j+1)))]+=prefix*suffix
                    nxt.setdefault(tail,Counter())[i]+=sum(last.values())
            states=nxt
        for j,k in states[0].items():
            adj[(1,j+1)]+=k
        # A most different compatible circle, measured by adjacent pairs in common.
        def edge(i,j): return int(abs(i-j) in (1,n-1))
        @lru_cache(None)
        def different(mask,last):
            if not mask: return (edge(last,0),())
            def candidates():
                for i in moves(mask):
                    rest=mask^bits[i]
                    if ways(rest):
                        cost,order=different(rest,i)
                        yield cost+edge(i,last),(i+1,)+order
            return min(candidates())
        cost,seq=different(first,0)
        if cost<mincost:
            mincost=cost
            witness=(1,)+seq
        ways.cache_clear()
        different.cache_clear()
    out=dict(count=count,nonempty_graphs=graphs)
    if detail and count:
        assert sum(adj.values())==count*n
        assert all(sum(k for edge,k in adj.items() if i in edge)==2*count for i in range(1,n+1))
        if not directed: assert all(fits(witness,r) for r in rows.values())
        out.update(min_shared_edges=mincost,alternative=witness,
                   forced=[pair for pair,k in sorted(adj.items()) if k==count],
                   possible=len(adj),adjacency=[[*pair,k] for pair,k in sorted(adj.items())])
    return out


def evaluate():
    allrows=FACES.copy()
    # Vary which appearance of 19 is kept, and restore or omit 16 on HT 122a.
    extra16=(3,4,6,13,16,14,15,19,1)
    misplaced19=(3,4,6,13,14,19,15,1)
    both=(3,4,6,13,16,14,19,15,1)
    cases={'establish':orders(TRAIN,detail=True),
           'plus13':orders(dict(TRAIN,HT13=FACES['HT13'])),
           'plus10':orders(dict(TRAIN,HT10a=FACES['HT10a'])),
           'all':orders(allrows,detail=True)}
    for k,row in [('restore16',extra16),('early19',misplaced19),('both',both)]:
        cases[k]=orders(dict(allrows,HT122a=row),detail=True)
    # Treat the authors’ chosen direction of every row as given, even when
    # its orientation was selected after seeing the sequence.
    oriented={k:(v[::-1] if k in ('HT13','HT10a','HT6b') else v) for k,v in FACES.items()}
    cases['fixed_directions']=orders(oriented,directed=True,detail=True)
    cases['fixed_with16']=orders(dict(oriented,HT122a=extra16),directed=True,detail=True)
    cases['join85']=orders(dict(oriented,HT85a=tuple(range(1,14))),directed=True,detail=True)
    cases['read_ARU']=orders(dict(FACES,HT9b=(14,18,15,16,17)))
    cases['train_directions']=orders(TRAIN,directed=True)
    # An internal occurrence of any repeated label cannot occur on one
    # strict traversal. Endpoint returns are allowed explicitly in reduce_row.
    assert all(fits(ALL,r) for r in FACES.values())
    return dict(positions=NAMES,faces=FACES,unrestricted=factorial(18)//2,scenarios=cases)


if __name__=='__main__':
    data=evaluate()
    print('Unconstrained',data['unrestricted'])
    for key,res in data['scenarios'].items():
        print(key,{k:v for k,v in res.items() if k!='adjacency'})
    Path('results.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
