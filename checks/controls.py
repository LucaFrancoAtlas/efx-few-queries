"""Audit class coverage, counting of replies, split options and deliberate faults."""
from collections import Counter
from itertools import product, combinations
from pathlib import Path
import re
from reserve import require, Plan, Profile, SMALL, LARGE, split

ROOT = Path(__file__).resolve().parents[1]

def partial(h, size, reverse=True):
    # Different representation: one digit per good, row by row.
    words = []
    for i in range(h):
        line = ''
        for j in range(h):
            if i==j:
                line += '0'*size
            else:
                changed = (i<j) != (reverse and abs(i-j)==1)
                line += ('2'+'1'*(size-1) if changed else '1'+'2'*(size-1))
        line += '0'*(size-1)+'12'
        words.append([sum(1<<g for g,c in enumerate(line) if c==d) for d in '012'])
    minima = [1000]*(h+1)
    def walk(i,k,u):
        if i==h:
            minima[k]=min(minima[k],u.bit_count())
            return
        walk(i+1,k,u)
        for mask in words[i]:
            walk(i+1,k+1,u|mask)
    walk(0,0,0)
    return minima

def main():
    for size in (2,3):
        for h in range(3 if size==2 else 6,11):
            a = partial(h,size)
            require(all(x>=size*k for k,x in enumerate(a)),(h,size,a))
            print('size',size,'h',h,'partial',4**h,'minima',*a[1:])
    bad = partial(6,3,False)
    require(bad[-1]<18,'lost orientation control')
    print('No neighbour reversal, h=6, triple demand 18, minimum union',bad[-1])
    print('Reply reduction with first affirmative priority')
    for h in range(6,10):
        hist = Counter()
        for seq in product(('YY','YN','NY','NN'),repeat=h):
            digits = tuple(0 if r[0]=='Y' else 1 if r[1]=='Y' else 2 for r in seq)
            hist[digits]+=1
        require(len(hist)==3**h and all(c==2**w.count(0) for w,c in hist.items()),'reduction')
        print(h,len(hist)*9,'class cases from',sum(hist.values())*9,'binary/category cases')
    print('Feasibility of ordered splits, column order 00 01 02 10 11 12 20 21 22')
    for chars in ['00UUDD','01UUDD','11UUDD','001UUD','001UDD','011UUD','011UDD',
                  '0011UU','0011UD']:
        possible = [split(chars,a,b) for a,b in product(range(3),repeat=2)]
        print(chars,*[x or '-' for x in possible])
    require(split('001UDD',0,1) is None and split('001UUD',0,1),'choice of common goods')
    # One long row of bit 1. Its own block plus a0 have types 001.
    p = Profile(Plan(6),(2,0,0,0,0,0),True)
    require(p.f == (3|(1<<12)),'three-good control')
    # Search for a failure if we ignore the minority condition.
    for q in (3,4):
        for word in product(range(3),repeat=6):
            if word.count(0)!=6-q:
                continue
            p=Profile(Plan(6),word,True)
            if p.f or len(p.idx[p.major])!=2:
                continue
            z=1<<(12+1-p.major)
            for g in range(12):
                if not p.pool>>g&1 or g%2!=1-p.major:
                    continue
                r=z|(1<<g)|p.v.C
                if any((u&~r).bit_count()<k for u,k in p.tight):
                    require(split(str(g%2)*2+'UUDD',1,1),'admissible triples expected')
                    p.verify(p.paper(1,1),1,1,{})
                    print('Wrong y fails, correct y succeeds, categories 11, q',q,
                          'rows',''.join(map(str,word)),'wrong y',g)
                    break
            else:
                continue
            break
        else:
            raise ValueError('missing minority control')
    # Impossible category 1 for a triple meeting both sides.
    try:
        p.verify((p.v.anchors|p.v.C,'1UD0UD'),1,1,{})
    except ValueError as ex:
        require(str(ex)=='category error','unexpected control failure')
    else:
        raise ValueError('bad split accepted')
    src=(ROOT/'paper/EFX.tex').read_text(encoding='utf-8')
    block=src.split('the following lines contain')[1].split('end{tabular}')[0]
    digits=re.findall('[012]{10,}',block)
    words=[w for line in (ROOT/'bases/plans.txt').read_text().splitlines() for w in line.split()[1:]]
    require(digits==words,'finite rows differ from manuscript')
    section=src.split('An explicit split}')[1].split('end{tabular*}')[0]
    rows=[row for row in section.splitlines() if row.startswith(('$(0,','$(1,','$(2,'))]
    require(len(rows)==9,'split table length')
    for i,row in enumerate(rows):
        cols=row.split('&')
        require(cols[0].strip()==f'$({i//3},{i%3})$','category order')
        words=[''.join(re.findall(r'[01UD]{3}',col)) for col in cols[1:]]
        require(words==[SMALL[i]+('1UU1DD' if i==4 else ''),LARGE[i]],'printed templates')
    print('PASS controls and printed tables')

if __name__=='__main__':
    main()
