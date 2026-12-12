"""The field F_128 with X^7=X+1."""
from itertools import combinations
from collections import Counter,defaultdict
pows=[1]
for _ in range(127):
    q=pows[-1]<<1
    pows.append(q^131 if q&128 else q)
assert set(pows)==set(range(1,128)) and pows[-1]==1
lg={x:i for i,x in enumerate(pows[:-1])}
def mul(a,b):
    return pows[(lg[a]+lg[b])%127] if a and b else 0
def D(a,b,k=1):
    return mul(a,b and pows[(lg[b]<<k)%127])^mul(b,a and pows[(lg[a]<<k)%127])
def plane(a,b,c):
    return tuple(sorted((a,b,a^b,c,c^a,c^b,c^a^b)))
def getbase(B):
    return B[0],B[1],next(z for z in B if z not in (B[0],B[1],B[0]^B[1]))
def planes():
    for a,b in combinations(range(1,128),2):
        if b>a^b:continue
        for c in range(b+1,128):
            if c<min(c^a,c^b,c^a^b):
                yield plane(a,b,c)
def trans(B,k=1):
    x,y,z=getbase(B)
    return plane(D(x,y,k),D(y,z,k),D(z,x,k))
if __name__=='__main__':
    P=list(planes())
    Q=[trans(B)for B in P]
    assert len(P)==len(set(Q))==11811
    print(Counter((len(set(B)&set(P[0])),len(set(T)&set(Q[0]))) for B,T in zip(P,Q)))
    mask=lambda b:sum(1<<x for x in b)
    A=[mask(x)for x in P]
    I=[mask(x)for x in Q]
    print(Counter((sum(1 for x,y in zip(A,I) if (y&m).bit_count()==3 and (x&n).bit_count()==3),sum(1 for x,y in zip(A,I) if (y&m).bit_count()==3 and (x&n).bit_count()==1)) for n,m in zip(A[:93],I[:93])))
