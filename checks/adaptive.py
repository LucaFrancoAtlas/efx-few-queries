"""Finite cross-checks for the last page. Exceptions are encoded by their support."""
from itertools import combinations, product
from pathlib import Path

def check(ok, context):
    if not ok:
        raise RuntimeError(context)

def profiles(m):
    return [set(E) for j in range(3) for E in combinations(range(m),j)]

def test8():
    options=profiles(8)
    leaves=set()
    agree=['cd axz byw','bc axy dzw','ac dzw byx','ab cyz dxw']
    differ=['def ax bcy','bcf ax dey','ab efy cdx','ab cdy efx']
    text=(Path(__file__).resolve().parents[1]/'paper/EFX.tex').read_text(encoding='utf-8')
    for x,y in zip(agree,differ):
        line=' & '.join('$'+z+'$' for z in (x+' '+y).split())
        check(line in text,line)
    for A,B,C in product(options,repeat=3):
        q1,q2=bool(A&{0,1}),bool(A&{2,3})
        if q1==q2:
            mapping=dict(zip('abcdxyzw',range(8) if not q1 else [4,5,6,7,0,1,2,3]))
            table=agree
        else:
            mapping=dict(zip('abxycdef',range(8) if not q1 else [2,3,0,1,4,5,6,7]))
            table=differ
        def goods(word):
            return {mapping[l] for l in word}
        nb=bool(B&goods('ax'))
        nc=bool(C&goods('by' if q1==q2 else 'cd' if nb else 'bc'))
        leaves.add((q1,q2,nb,nc))
        result=[goods(w) for w in table[2*nb+nc].split()]
        check(sorted(x for b in result for x in b)==list(range(8)),result)
        check(all(len(b-E)>=2 for b,E in zip(result,(A,B,C))),(A,B,C,result))
    check(len(leaves)==16,leaves)
    print('8 goods, profiles',len(options)**3,'leaves',len(leaves),'OK')

def test6():
    M=set(range(6))
    options=profiles(6)
    for A,B in product(options,repeat=2):
        X,Y=set(range(3)),set(range(3,6))
        if A&X and A&Y:
            b=Y if B&X else X
        else:
            a0,a1,a2,x,y,z=[0,1,2,3,4,5] if not A&X else [3,4,5,0,1,2]
            b={a2,y,z} if B&{a0,a1,x} else {a0,x,z}
        check(len((M-b)-A)>=2 and len(b-B)>=2,(A,B,b))
    # For depth two each agent must receive a test. Symmetry fixes who starts.
    hard=[E for E in options if len(E)==2]
    choices=[set(X) for k in range(7) for X in combinations(range(6),k)]
    triples=[X for X in choices if len(X)==3]
    def safe(Q,no):
        types=[E for E in hard if bool(Q&E)==no]
        return {i for i,t in enumerate(triples) if all(not e<=t for e in types)}
    table=[[safe(Q,ans) for ans in [False,True]] for Q in choices]
    # An unattainable answer has all triples available. Ignore it explicitly.
    def replies(Q):
        return {bool(Q&E) for E in hard}
    replysets=list(map(replies,choices))
    opposite=[triples.index(M-X) for X in triples]
    count=0
    for i,Q in enumerate(choices):
        branches=[]
        for u in replysets[i]:
            a={opposite[k] for k in table[i][u]}
            wins=[]
            for j,P in enumerate(choices):
                count+=1
                wins.append(all(a&table[j][v] for v in replysets[j]))
            branches.append(any(wins))
        check(not all(branches),('winning query',Q))
    print('6 goods, profiles',len(options)**2,'depth-two second tests',count,'winning roots 0')

def cycle():
    cases=0
    for s in range(3,12):
        for rejected in product((False,True),repeat=s):
            B=[{2*i,2*i+1} for i in range(s)]
            banned=[x.copy() for x in B]
            ids=[i for i in range(s) if rejected[i]]
            if len(ids)==1:
                b=ids[0]
                free=iter(sorted(B[b])+list(range(2*s+3,3*s)))
                B[b]=set(range(2*s,2*s+3))
                for i in range(s):
                    if i!=b:
                        B[i].add(next(free))
            else:
                for i,j in zip(ids,ids[1:]+ids[:1]):
                    B[i]=banned[j].copy()
                for i in range(s):
                    B[i].add(2*s+i)
            check(sorted(x for t in B for x in t)==list(range(3*s)),(s,B))
            for i,t in enumerate(B):
                check(len(t)==3 and (not t&banned[i] if rejected[i] else banned[i]<=t),(s,i,B))
            cases+=1
    print('Rotation for s=3..11, reply words',cases,'OK')

if __name__=='__main__':
    test8()
    test6()
    cycle()
    print('PASS adaptive')
