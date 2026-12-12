"""Project necessary incidence equations through one point. Coordinates are binary."""
from collections import Counter
from itertools import combinations,combinations_with_replacement
from functools import reduce
from pathlib import Path
from operator import xor
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'catalog'))
from catalog import catalog, BLADES
from struct import pack

def bits(x):
    while x:
        t=x&-x
        yield t.bit_length()-1
        x-=t

def add(D,u):
    while u:
        j=u.bit_length()-1
        if j in D:
            u^=D[j]
        else:
            D[j]=u
            break

def lin(v,images):
    return reduce(xor,(images[i]for i in bits(v)),0)

def det(a,i,j,k):
    x,y,z=a
    return sum((x>>s)&(((y>>u)&(z>>v))^((y>>v)&(z>>u)))&1
               for s,u,v in [(i,j,k),(j,k,i),(k,i,j)])&1

def plane(t):
    x,y,z=t
    return sorted([x,y,z,x^y,y^z,z^x,x^y^z])

V=range(1,64)
lines=[(x,y,x^y) for x,y in combinations(V,2) if y<x^y]
idx={l:i for i,l in enumerate(lines)}
planes=[(x,y,t) for x,y,z in lines for t in range(y+1,64) if t<min(x^t,y^t,z^t)]
assert len(planes)==1395 and len(lines)==651
directions=[sum(1<<v for v in V if (v&a).bit_count()%2==(v&b).bit_count()%2==0)
            for a,b,c in lines]
def contained(U,W):
    return all(W>>p&1 for p in U)
def subspaces():
    C=[0]*651
    for k,T in enumerate(planes):
        for x,y in combinations(plane(T),2):
            if y<x^y:C[idx[x,y,x^y]]|=1<<k
    assert all(t.bit_count()==15 for t in C)
    return C

# RHS bits 0 (constant) and i+1 (whether the ith line belongs to the spread).
# Unknowns start at bit 652.
def affine_solution(columns):
    M={}
    def put(x,y=0):add(M,(x<<652)|y)
    P=[sum(det(T,*a)<<k for k,T in enumerate(planes)) for a in combinations(range(6),3)]
    for i,j,k in combinations_with_replacement(range(20),3):
        put(P[i]&P[j]&P[k])
    print('cubic',len(M))
    for col in columns:
        put(col)
    print('with lines',len(M))
    for W in directions:
        u=sum(1<<i for i,T in enumerate(planes)if contained(T,W))
        v=sum(1<<i for i,L in enumerate(lines)if contained(L,W))
        assert u.bit_count()==15 and v.bit_count()==35
        put(u,1|(v<<1))
    print('with solids',sum(j>=652 for j in M),'consistency',sum(j<652 for j in M))
    # Hyperplanes of the six-dimensional point quotient.
    for h in V:
        W=sum(1<<v for v in V if (v&h).bit_count()%2==0)
        inside=sum(1<<i for i,T in enumerate(planes) if contained(T,W))
        for i,j in combinations_with_replacement(range(20),2):
            put(P[i]&P[j]&inside)
        cnt=[0]*64
        for k,L in enumerate(lines):
            if contained(L,W):
                for x in L:
                    cnt[x]|=2<<k
        for k,L in enumerate(lines):
            if contained(L,W):
                put(inside&columns[k],1^cnt[L[0]]^cnt[L[1]]^cnt[L[2]])
    print('residual',sum(j>=652 for j in M),'consistency',sum(j<652 for j in M))
    X=[1<<i for i in range(652)]
    k=0
    for i in range(652,652+1395):
        if i in M:
            X.append(lin(M[i]^(1<<i),X))
        else:
            X.append(1<<(652+k));k+=1
    print("free",k)
    return X[652:],[w for j,w in M.items() if j<652]

def normalized(C):
    for ell,mask in zip(lines,C):
        coset=lambda z:min(z,*(z^u for u in ell))
        a=[j for j in bits(mask)]
        b=[coset(next(v for v in plane(planes[j]) if v not in ell)) for j in a]
        assert len(set(b))==15 and 0 not in b
        coord={0:0}
        k=1
        for y in b:
            if y not in coord:
                coord.update({x^y:t^k for x,t in coord.items()})
                k*=2
        assert k==16
        yield [j for y,j in sorted(zip([coord[y] for y in b],a))]

def store(f,t,n=2):
    f.write(t.to_bytes(n,'little'))

def write_geometry(path):
    with path.open('wb') as f:
        for t in planes:
            b=sum(det(t,*a)<<k for k,a in enumerate(combinations(range(6),3)))
            w=[BLADES[t[(i+1)%3],t[(i+2)%3]] for i in range(3)]
            f.write(pack('<I3H3B',b,*w,*t))

def run():
    out=Path('local')
    out.mkdir(exist_ok=True)
    write_geometry(out/"geom.bin")
    C=subspaces()
    X,A=affine_solution(C)
    assert max(x.bit_length()for x in X)==911
    # Rows in A have no plane variables. We do not need to use them.
    with (out/'model.bin').open('wb') as f:
        for t in X:
            store(f,t>>652,40)
        for k in range(652):
            store(f,sum(((x>>k)&1)<<j for j,x in enumerate(X)),176)
        for r in normalized(C):
            for j in r:store(f,j)
        for W in directions:
            for i,T in enumerate(planes):
                if contained(T,W):store(f,i)
    count=Counter()
    with (out/'star.bin').open('wb') as f:
        for i,k,n,L in catalog(Path('../catalog/local/spread.zip')):
            sel=[idx[tuple(sorted(t))]for t in L]
            r=n[2]+4*n[3]+10*n[4]
            count[r>=30]+=1
            store(f,r);store(f,k);store(f,n[4])
            for t in sorted(sel):store(f,t)
    print('low and high',count[False],count[True])
    assert (count[False],count[True])==(129901,1143)

if __name__=='__main__':run()
