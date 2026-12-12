from itertools import combinations
from collections import Counter
E=list(combinations(range(8),2))
A=[tuple(x for x in range(8)if (x&w).bit_count()%2==b) for w in range(1,8) for b in [0,1]]
C=[sum(1<<E.index(e) for e in combinations(a,2))for a in A]
def basis(R):
    d={}
    for r in R:
        while r:
            i=r.bit_length()-1
            if i not in d:
                d[i]=r
                break
            r^=d[i]
    return d
def wt(c):return c.bit_count()
def sig(e):
    return sum(((e&c).bit_count()&1)<<i for i,c in enumerate(C))
E4=[sum(1<<i for i in L) for L in combinations(range(28),4)]
def good(e):
    return all(wt(e&c)<=2 for c in C)
E4=[e for e in E4 if good(e)]
if __name__=='__main__':
    print(len(basis(C)),len(E4),Counter(sum((e&c).bit_count()==2 for c in C)for e in E4))
    print('signature ranks',len(basis(map(sig,E4))),Counter(Counter(map(sig,E4)).values()))
