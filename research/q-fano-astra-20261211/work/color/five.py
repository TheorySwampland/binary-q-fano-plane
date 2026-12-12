from itertools import combinations
from collections import Counter,defaultdict
V=range(1,32)
def ker(x,y):return frozenset(i for i in V if not (x&i).bit_count()%2 and not (y&i).bit_count()%2)
L=[ker(x,y) for x,y in combinations(V,2)if y<(x^y)]
a=ker(1,2); b=ker(4,8)
R=[t for t in L if len(a&t)==len(b&t)==1]
def sg(B,C):return next(iter(B&C))
def datum(W):
    d=Counter(v for B in W for v in B)
    typ=tuple(sum(t==j for t in d.values())for j in range(6,1,-1))
    S=[]
    for B in W:
        h=Counter(sg(B,C) for C in W if C!=B)
        s=0
        for x in B:s^=x*(h[x]&1)
        S.append((tuple(sorted(n for n in h.values() if n)),h[s],s!=0))
    return (typ,tuple(sorted(S)))
if __name__=='__main__':
    c=Counter()
    for X in combinations(R,3):
        if all(len(x&y)==1 for x,y in combinations(X,2)):
            c[datum((a,b,*X))]+=1
    print(len(R),len(c))
    for k,v in c.items():print(v,k)
