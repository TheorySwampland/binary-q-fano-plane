"""Exhaustive small pencil checks for the Pluecker dimension bound. Python 3.10+."""
from functools import reduce
from itertools import combinations
from operator import xor

# Bits of a k-form are indexed by lexicographically ordered k-subsets of 0,...,5.
PAIRS=list(combinations(range(6),2))
TRIPLES=list(combinations(range(6),3))
A=8985

def parity(x):
    return x.bit_count() & 1

def positions(x):
    while x:
        t=x&-x
        yield t.bit_length()-1
        x-=t

def basis(rows):
    b={}
    for x in rows:
        while x:
            j=x.bit_length()-1
            if j not in b:
                b[j]=x
                break
            x^=b[j]
    return b

def blade(x,y):
    return sum(((((x>>i)&(y>>j))^((y>>i)&(x>>j)))&1)<<k
               for k,(i,j) in enumerate(PAIRS))

def weight_matrix(b):
    return [sum(parity(b & blade(1<<i,1<<j))<<j for j in range(6))
            for i in range(6)]

def rank(b):
    return len(basis(weight_matrix(b)))

def transvection(u):
    # v -> v + A(v,u) u
    w=[(1<<i)^ (u*parity(A&blade(1<<i,u))) for i in range(6)]
    v=[blade(w[i],w[j]) for i,j in PAIRS]
    def pullback(b):
        return sum(parity(r&b)<<i for i,r in enumerate(v))
    small=[pullback(b) for b in range(128)]
    large=[pullback(b<<7) for b in range(256)]
    return lambda b: small[b&127]^large[b>>7]

def representatives():
    assert rank(A)==6
    moves=[transvection(u) for u in range(1,64)]
    assert all(m(A)==A for m in moves)
    unseen=set(range(1<<15))-{0,A}
    while unseen:
        b=min(unseen)
        orbit=[b]
        unseen.remove(b)
        for v in orbit:
            for m in moves:
                t=m(v)
                if t in unseen:
                    orbit.append(t)
                    unseen.remove(t)
        yield b,len(orbit)

def spread_ranks(b):
    # Enumerate all common totally isotropic line spreads, branching on
    # an uncovered point with fewest currently possible incident lines.
    V=range(1,64)
    lines=[(x,y,x^y) for x,y in combinations(V,2) if y<x^y
           and not parity(A&blade(x,y)) and not parity(b&blade(x,y))]
    by=[0]*64
    for j,L in enumerate(lines):
        for v in L:
            by[v]|=1<<j
    hits=[(1<<x)|(1<<y)|(1<<z) for x,y,z in lines]
    exc=[by[x]|by[y]|by[z] for x,y,z in lines]
    values=[blade(x,y) for x,y,z in lines]
    counts=[0]*16
    picked=[]
    def visit(points,left):
        if not points:
            counts[len(basis(picked))]+=1
            return
        low=1<<10
        for v in positions(points):
            s=left & by[v]
            if not s:
                return
            if s.bit_count()<low:
                low=s.bit_count()
                options=s
                if low==1:
                    break
        for j in positions(options):
            picked.append(values[j])
            visit(points^hits[j],left&~exc[j])
            picked.pop()
    visit((1<<64)-2,(1<<len(lines))-1)
    return {i:c for i,c in enumerate(counts) if c}

def partitions(S):
    if not S:
        yield 0
        return
    for j in range(1,len(S)):
        for m in partitions(S[1:j]+S[j+1:]):
            yield m | (1<<PAIRS.index((S[0],S[j])))

MATCHES=list(partitions(tuple(range(6))))

def pf(b):
    return parity(sum(1<<k for k,m in enumerate(MATCHES) if b&m==m))

def derivative(b):
    # Coordinates of the formal derivative of the cubic Pfaffian.
    h=0
    for m in MATCHES:
        for i in positions(m):
            w=m^(1<<i)
            if b&w==w:
                h^=1<<i
    return h

def wedge(u,b):
    return sum((sum(((u>>i)&(b>>PAIRS.index(tuple(j for j in t if j!=i))))&1
                    for i in t)&1)<<k for k,t in enumerate(TRIPLES))

UNIT=[1<<i for i in range(6)]
POINTS=UNIT+[(1<<i)|(1<<j) for i,j in PAIRS]
WEDGE=[[wedge(v,1<<j) for j in range(15)]for v in POINTS]

def data(b,t):
    # q_(b,t)(y,z) = pf(b) z^2 + G(y) z + R(y).
    # R recorded by its 21 values, including at sums of two basis vectors.
    h=derivative(b)
    g=r=0
    for i,row in enumerate(WEDGE):
        iv=sum(parity(t&v)<<j for j,v in enumerate(row))
        if i<6:
            g|=parity(h&iv)<<i
        r|=parity(b&derivative(iv))<<i
    return g,r

def qgood(b,g,r):
    # Polar rank 6, nonzero value on the radical.
    rows=[(g>>i&1)<<6 for i in range(6)]+[g]
    for k,(i,j) in enumerate(PAIRS):
        if ((r>>(6+k))^(r>>i)^(r>>j))&1:
            rows[i]|=1<<j
            rows[j]|=1<<i
    D=basis(rows)
    if len(D)!=6:
        return False
    v=1<<next(i for i in range(7) if i not in D)
    for i in sorted(D):
        v|=parity(v&D[i])<<i
    assert v and all(not parity(v&w) for w in rows)
    return parity(r&63&v)^((v>>6)&pf(b))^parity(g&v)*(v>>6)^parity(sum(
        (1<<k) for k,(i,j) in enumerate(PAIRS)
        if (v>>i)&(v>>j)&((r>>(6+k))^(r>>i)^(r>>j))&1))

def sum_at(columns,u):
    return reduce(xor,(columns[i] for i in positions(u)),0)

def table(columns):
    t=[0]
    for x in columns:
        t += [v^x for v in t]
    return t

def gaussian(columns):
    # Return a basis for the nullspace and one preimage per target in the image.
    rows={}
    free=[]
    for j,v in enumerate(columns):
        s=1<<j
        while v:
            i=v.bit_length()-1
            if i not in rows:
                rows[i]=(v,s)
                break
            w,u=rows[i]
            v^=w
            s^=u
        if not v:
            free.append(s)
    image={0:0}
    for w,u in rows.values():
        image.update({v^w:s^u for v,s in image.items()})
    return free,image

class QuadraticMap:
    def __init__(self,b):
        self.b=b
        values=[data(b,1<<i) for i in range(20)]
        self.linear=[v[0] for v in values]
        self.square=[v[1] for v in values]
        self.cross=[[0]*20 for _ in range(20)]
        for i,j in combinations(range(20),2):
            self.cross[i][j]=self.cross[j][i]=(data(b,(1<<i)|(1<<j))[1]
                                               ^ self.square[i]^self.square[j])
    def G(self,t):
        return sum_at(self.linear,t)
    def R(self,t):
        return sum_at(self.square,t)^reduce(xor,(self.cross[i][j] for i,j in
                                                 combinations(positions(t),2)),0)
    def H(self,t,u):
        return reduce(xor,(sum_at(self.cross[i],u) for i in positions(t)),0)

def first_forms(M):
    # Normalization by (y,z) -> (y,z+u(y)).
    pivots=basis(wedge(v,M.b) for v in UNIT)
    assert len(pivots)==6 and all(not M.G(v) for v in pivots.values())
    mask=sum(1<<i for i in pivots)
    free,_=gaussian(M.linear)
    return [t for t in table(free) if not t&mask and qgood(M.b,0,M.R(t))]

def extension_count(first,M,b):
    N=QuadraticMap(b)
    S=QuadraticMap(A^b)
    # Test q_(A,a)+q_(b,t)=q_(A+b,a+t).  First solve the six linear
    # equations on t. The remaining equations are at most quadratic.
    free,lift=gaussian(x^y for x,y in zip(S.linear,N.linear))
    assert len(free)==14 and len(lift)==64
    T=table(free)
    ones=(1<<len(T))-1
    # Bit j of X[i] equals bit i of j, so each row tests all of T.
    X=[(ones//((1<<(1<<i))+1))<<(1<<i) for i in range(len(free))]
    quadratic=[0]*21
    for i,j in combinations(range(len(free)),2):
        for bit in positions(M.H(free[i],free[j])):
            quadratic[bit]^=X[i]&X[j]
    count=good=0
    for a in first:
        t0=lift[S.G(a)]
        const=N.R(a)^M.R(t0)^S.H(a,t0)
        coeff=[M.R(v)^M.H(t0,v)^S.H(a,v) for v in free]
        active=ones
        for j,y in enumerate(quadratic):
            val=y^reduce(xor,(x for x,z in zip(X,coeff) if z>>j&1),0)
            active&=val if const>>j&1 else ~val
            if not active:
                break
        for k in positions(active):
            t=t0^T[k]
            assert S.G(a^t)==M.G(a)^N.G(t)
            assert S.R(a^t)==M.R(a)^N.R(t)
            count+=1
            if qgood(b,N.G(t),N.R(t)) and qgood(A^b,S.G(a^t),S.R(a^t)):
                good+=1
    return count,good

if __name__=='__main__':
    M=QuadraticMap(A)
    first=first_forms(M)
    print('first forms',len(first))
    assert len(first)==120
    for b,size in representatives():
        u,v=rank(b),rank(A^b)
        print('pencil',b,size,u,v)
        if (u,v) in [(4,4),(6,6)]:
            st=spread_ranks(b)
            print('  rank distribution',st)
            assert set(st)=={13}
        if (u,v)==(4,6):
            count,good=extension_count(first,M,b)
            print('  extensions, both nonsingular',count,good)
            assert good==0
