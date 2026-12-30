"""Audit two rules for m=2h+6. Only standard Python 3.10+."""
from itertools import product, combinations
from collections import Counter
from functools import lru_cache

def require(test, msg):
    if not test:
        raise ValueError(msg)

def members(mask):
    while mask:
        x = mask & -mask
        yield x.bit_length() - 1
        mask ^= x

def take(mask):
    require(mask, 'no filler')
    return mask & -mask

def bit(i, j):
    return int(i < j) ^ int(abs(i-j) == 1)

def accepts(k, count):
    return (count >= 2, count in (0, 3), count <= 1)[k]

@lru_cache(None)
def split(symbols, a, b):
    """Try 20 ordered splits if needed. No look-ahead at pair assignments."""
    for left in combinations(range(6), 3):
        t = ''.join(symbols[i] for i in left)
        u = ''.join(x for i, x in enumerate(symbols) if i not in left)
        if accepts(a, sum(x in '1U' for x in t)) and accepts(b, sum(x in '0U' for x in u)):
            return t + u
    return None

SMALL = '1UD0UD 0UU1DD 01UUDD 0DD1UU 0DD0UU 1UU0DD 01DUUD 1DD0UU 0UD1UD'.split()
LARGE = '0110UD 11D00U 01U01D 11U00D 11U00U 00D11U 01D01U 00U11D 0011UD'.split()

class Plan:
    def __init__(self, h):
        self.h = h
        self.c = 2*h+2
        self.base = (1 << self.c)-1  # blocks, then a_0, a_1
        self.all = (1 << (self.c+4))-1
        self.U, self.D = 3 << self.c, 12 << self.c
        self.C = self.U | self.D
        evens = self.base // 3
        self.typ = [evens, evens*2]
        self.X = [self.U | self.typ[1], self.U | self.typ[0]]
        self.anchors = 3 << (2*h)
        self.parts = []
        for i in range(h):
            short = (3 << (2*i)) | self.C
            long0 = (1 << (2*h)) | sum(1 << (2*j+bit(i,j)) for j in range(h) if i != j)
            long1 = self.all ^ (short | long0)
            self.parts.append((short,long0,long1))

class Profile:
    def __init__(self, v, s, full):
        self.v, self.s = v, s
        self.rows = [p[d] for p,d in zip(v.parts,s)]
        self.idx = [[i for i,d in enumerate(s) if d==t+1] for t in (0,1)]
        self.major = int(len(self.idx[1]) > len(self.idx[0]))
        self.pool = v.anchors | sum(3 << (2*i) for i,d in enumerate(s) if d)
        if self.pool==v.anchors:
            self.pool = v.base
        self.f = v.base
        for r in self.rows:
            self.f &= ~r
        self.nf = self.f.bit_count()
        require(self.nf<=3 and not self.f & ~self.pool, 'mandatory goods')
        require(0 in s or self.nf<=1, 'all long')
        require(s.count(0)<v.h-2 or self.nf>=2, 'small q')
        self.tight = []
        if full:
            groups = [(0,0)]
            for r in self.rows:
                groups += [(u|r,k+2) for u,k in groups]
            for u,need in groups:
                if u.bit_count()<need+6:
                    self.tight.append((u,need))

    def two(self, same):
        v, b = self.v, self.major
        z = self.f or (1 << (v.c-2+(1-b)))
        options = self.pool & ~z
        if not self.f and len(self.idx[b])==2:
            minority = self.idx[1-b]
            options = sum(3 << (2*i) for i in minority)
            for i in minority:
                options &= ~self.rows[i]
            require(all(options & t for t in v.typ),'minority')
        target = int(bool(z & v.typ[1])) ^ (not same)
        return z | take(options & v.typ[target])

    def four(self):
        r = self.f
        for t in self.v.typ:
            while (r&t).bit_count()<2:
                r |= take(self.pool & t & ~r)
        require(r.bit_count()==4,'balanced reserve')
        return r

    def submitted(self,a,b):
        v = self.v
        r = self.f if self.nf>=2 else self.two(a==b==1)
        if r.bit_count()==2:
            digits = ''.join(str(g%2) for g in members(r))
            tpl = split(digits+'UUDD',a,b)
            if tpl:
                return r | v.C, tpl
        if a==b==1:
            return self.four() | v.U, '11U00U'
        if self.nf==2:
            t = int(bool(r & v.typ[1]))
            require(r & v.typ[t] == r and 1 in (a,b), 'unexpected equal types')
            r |= take(self.pool & v.typ[1-t] & ~r)
        digits = ''.join(str(g%2) for g in members(r))
        for word, c in [('UUD',v.U|take(v.D)),('UDD',take(v.U)|v.D)]:
            tpl = split(digits+word,a,b)
            if tpl:
                return r|c,tpl
        raise ValueError('no three-c split')

    def paper(self,a,b):
        v,k = self.v,3*a+b
        if self.nf<=1:
            r = self.two(k==4)
            tpl = '1UU1DD' if k==4 and r&v.typ[1] else SMALL[k]
            return r | v.C,tpl
        return self.four() | (v.U if k==4 else take(v.U)|take(v.D)),LARGE[k]

    def verify(self, out, a, b, cache):
        v = self.v
        r, word = out
        require(r.bit_count()==6 and self.f & ~r==0, 'mandatory goods lost')
        available = dict(zip('01UD',[*v.typ,v.U,v.D]))
        left = r
        bundles = [0,0]
        for j, ch in enumerate(word):
            x = take(available[ch]&left)
            left ^= x
            bundles[j//3] |= x
        require(not left and len(word)==6,'split error')
        for j, k in enumerate((a,b)):
            require(accepts(k,(v.X[j]&bundles[j]).bit_count()),'category error')
        if r not in cache:
            for u, need in self.tight:
                require((u & ~r).bit_count() >= need, 'Hall violation')
            cache[r] = self.match(r)
        # Direct EFX on a compatible profile. H=10, two values 1,4 per agent.
        # Pair bundles are clean by the verified matching. Each pair owner
        # can place one exception in each of the two unchosen classes.
        for j, k in enumerate((a,b)):
            x = v.X[j]
            lo = take(x if k else v.all ^ x)
            hi = take((x if k==2 else v.all ^ x) & ~lo)
            def value(t):
                return 10*t.bit_count()-9*bool(t&lo)-6*bool(t&hi)
            require((0 if value(x)==10*x.bit_count() else
                     1 if value(x)>=10*(x.bit_count()-1) else 2)==k,'realization')
            own = value(bundles[j])
            other = bundles[1-j]
            require(own >= max(value(other ^ (1<<g)) for g in members(other)),'EFX')
            require(own >= 10, 'EFX against a pair')

        return cache[r], bundles

    def match(self, r):
        free = self.v.all ^ r
        owner = {}
        def move(i):
            nonlocal free, seen
            avail = free & self.rows[i]
            if avail:
                x = take(avail)
                owner[x] = i
                free ^= x
                return True
            while self.rows[i] & ~seen & ~r:
                x = take(self.rows[i] & ~seen & ~r)
                seen |= x
                if move(owner[x]):
                    owner[x] = i
                    return True
            return False
        for i in range(self.v.h):
            for _ in range(2):
                seen = 0
                require(move(i),'matching failure')
        counts = [0]*self.v.h
        for x,i in owner.items():
            require(x & self.rows[i] and not x & r,'pair not clean')
            counts[i]+=1
        require(not free and all(k==2 for k in counts),'partition failure')
        return owner

def hard(h):
    indices = [0,1,2,h//2,h-3,h-2,h-1]
    cases = set()
    for q in range(5):
        for support in combinations(indices,q):
            for bits in product((1,2),repeat=q):
                s = [0]*h
                for i,d in zip(support,bits):
                    s[i] = d
                cases.add(tuple(s))
    for t in (0,1):
        for j in indices:
            cases.add((1+t,)*h)
            # Align every selected label in block j, then remove a row.
            s = [1+(t^bit(i,j)) if i!=j else 1+t for i in range(h)]
            for cut in [None]+indices:
                z = s[:]
                if cut is not None:
                    z[cut] = 0
                cases.add(tuple(z))
                z[j] = 0
                cases.add(tuple(z))
            for i in indices:
                for a,b in product((0,2-t),repeat=2):
                    z = [1+t]*h
                    z[i],z[j] = a,b
                    cases.add(tuple(z))
        for step in (2,3,5,7):
            cases.add(tuple(1+t if i%step else 2-t for i in range(h)))
    return sorted(cases)

def run(h, full):
    v = Plan(h)
    fs, rs = Counter(), Counter()
    total = raw = diff = 0
    for s in (product(range(3),repeat=h) if full else hard(h)):
        a=b=None
        try:
            p = Profile(v,s,full)
            fs[p.nf]+=1
            cache = {}
            for a,b in product(range(3),repeat=2):
                one, two = p.submitted(a,b), p.paper(a,b)
                p.verify(one,a,b,cache)
                p.verify(two,a,b,cache)
                total+=1
                rs[(one[0]&v.C).bit_count()]+=1
                diff+=one[0]!=two[0]
                if full:
                    raw+=1<<s.count(0)
        except Exception:
            print('CHECK h,rows,categories',h,s,a,b)
            raise
    if full:
        require(total==9*3**h and raw==9*4**h,'incomplete enumeration')
    print('ALL' if full else 'TARGETED',h,total,raw if full else '-',
          *[fs[i] for i in range(4)],*[rs[i] for i in (2,3,4)],diff,'OK',flush=True)
    return total

if __name__=='__main__':
    print('mode h cases raw_equivalent F0 F1 F2 F3 r2 r3 r4 different_sets status')
    full = sum(run(h,True) for h in range(6,10))
    extra = sum(run(h,False) for h in [10,11,12,16,23,32,63,70,100,128,180])
    print('PASS reserves',full,extra)
