"""Linear restrictions at singular points of the split alternating three-form."""
from itertools import combinations, product
from collections import Counter


def dot(x,y):
    return (x&y).bit_count()&1


def cross(x,y):
    return ((x>>1&1)*(y>>2&1)^(y>>1&1)*(x>>2&1)) | \
           (((x>>2&1)*(y&1)^(y>>2&1)*(x&1))<<1) | \
           (((x&1)*(y>>1&1)^(y&1)*(x>>1&1))<<2)


def phi(x,y):
    a,b,t = x&7,x>>3&7,x>>6
    c,d,u = y&7,y>>3&7,y>>6
    return (cross(a,c)^t*d^u*b) | ((cross(b,d)^t*c^u*a)<<3) | ((dot(a,d)^dot(b,c))<<6)


def q(x):
    return dot(x&7,x>>3) ^ (x>>6)


def basis(xs):
    d={}
    for x in xs:
        while x:
            a=x.bit_length()-1
            if a in d:
                x^=d[a]
            else:
                d[a]=x
                break
    return d


def annihilator(X):
    return tuple(basis(t for t in range(1,128) if all(not dot(t,x) for x in X)).values())


def subspace(X):
    out={0}
    for x in X:
        out|={a^x for a in out}
    return tuple(sorted(out))


V=range(1,128)
Z=tuple(x for x in V if not q(x))
D={x:tuple(y for y in V if not phi(x,y)) for x in Z}
E=tuple((x,y,x^y) for x,y in combinations(Z,2) if y<x^y and not phi(x,y))
pencil={x:tuple(i for i,L in enumerate(E) if x in L) for x in Z}
assert len(E)==len(Z)==63 and all(len(D[x])==7 and len(pencil[x])==3 for x in Z)
complement={L:tuple(1<<j for j in range(7) if j not in basis(L)) for L in E}
cnorm={x:annihilator(D[x]) for x in Z}


def outer(x,y):
    return sum(y<<(i*7) for i in range(7) if x>>i&1)


def coord(i,t):
    return sum(dot(t,x)<<(5*i+j) for j,x in enumerate(complement[E[i]]))


def pencil_rows():
    for x in Z:
        for t in cnorm[x]:
            yield sum(coord(i,t) for i in pencil[x])


def forms(n,rows):
    """All solutions x, expressed by their coordinate forms in free variables."""
    B=basis(rows)
    k=0
    F=[]
    for j in range(n):
        if j not in B:
            F.append(1<<k)
            k+=1
        else:
            u=B[j]^(1<<j)
            z=0
            while u:
                t=u&-u
                u-=t
                z^=F[t.bit_length()-1]
            F.append(z)
    return F


def subst(a,F):
    z=0
    while a:
        t=a&-a
        a-=t
        z^=F[t.bit_length()-1]
    return z


def tensor(a,b,n):
    return sum(b<<(i*n) for i in range(n) if a>>i&1)


def plucker(L):
    x,y=L[:2]
    return outer(x,y)^outer(y,x)


def info():
    print('ranks at points', Counter(len(basis(phi(x,y) for y in V)) for x in V))
    B=basis(pencil_rows())
    print('equations',len(B),'free',315-len(B),'line span',len(basis(map(plucker,E))))
    F=forms(315,B.values())
    print('line ranks',Counter(len(basis(F[5*i:5*i+5])) for i in range(63)))
    print('pencil ranks',Counter(len(basis(F[5*i+j] for i in pencil[x] for j in range(5))) for x in Z))
    print('h-rank',len(basis(tensor(t,plucker(L),49) for L in E for t in annihilator(L))))
    print('same point quotient ranks',Counter(len(basis(subst(coord(i,t),F) for i in pencil[x] for t in cnorm[x])) for x in Z))


if __name__=='__main__':
    info()
