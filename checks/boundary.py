"""Find short explicit Hall witnesses against extending the large template below h=6.
A failed pattern only excludes this class assignment with these triple conditions.
"""
from reserve import Plan, require, members
from itertools import product

def side_options(v,t,k):
    x=v.X[t]
    if k==1:
        return [(x,3),(v.all ^ x,3)]
    return [(x if k==0 else v.all ^ x,2)]

def failure(v,rows,a,b):
    # A two-slot condition leaves one unrestricted slot. A deficient Hall
    # subset cannot contain a slot adjacent to every good. Take all copies
    # of each represented restriction to maximize the demand.
    cert=[]
    for choice in product(side_options(v,0,a),side_options(v,1,b)):
        demands=[(v.parts[i][d],2) for i,d in enumerate(rows)]+list(choice)
        sums=[(0,0)]
        for x,multiplicity in demands:
            sums += [(u|x,need+multiplicity) for u,need in sums]
        for mask,(u,need) in enumerate(sums):
            if u.bit_count()<need:
                cert.append((tuple(members(mask)),need,tuple(members(u))))
                break
        else:
            return []
    return cert

def run(h):
    v=Plan(h)
    for rows in product(range(3),repeat=h):
        for a,b in product(range(3),repeat=2):
            cert=failure(v,rows,a,b)
            if cert:
                require(len(cert)==2**((a==1)+(b==1)),'missing orientation')
                print('h',h,'classes',''.join(map(str,rows)),'categories',str(a)+str(b))
                for i,(selected,need,items) in enumerate(cert):
                    print(' orientation',i,'rows',selected,'need',need,'see',len(items),items)
                return
    raise ValueError('expected a finite counterexample')

if __name__=='__main__':
    for h in (3,4,5):
        run(h)
    print('PASS boundary controls')
