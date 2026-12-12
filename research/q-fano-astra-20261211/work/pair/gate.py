"""Check two consequences for singular-line pencils with a second form."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'catalog'))
from rank import A, representatives, rank, blade, parity, positions


def check(b):
    # The singular contraction is b. The second contraction is the
    # nondegenerate A, replacing it by its sum with b if needed.
    V=range(1,64)
    rad=[x for x in V if all(not parity(b&blade(x,1<<j)) for j in range(6))]
    assert len(rad)==3
    if parity(A&blade(*rad[:2])):
        print('nonisotropic radical',b)
        return
    f=rank(A^b)
    assert f in (4,6)
    lines=[(x,y,x^y) for x,y in combinations(V,2) if y<x^y
           and not parity(A&blade(x,y)) and not parity(b&blade(x,y))]
    by=[0]*64
    for j,L in enumerate(lines):
        for x in L:
            by[x]|=1<<j
    hits=[sum(1<<v for v in L) for L in lines]
    exc=[by[x]|by[y]|by[z] for x,y,z in lines]
    tally=Counter()
    owner=[0]*64
    def visit(points,left):
        if not points:
            center=tuple(rad)==owner[rad[0]]
            for x in rad:
                t=next(z for z in owner[x] if z!=x)
                for y in rad:
                    if y==x:
                        continue
                    u=parity(A&blade(t,y))
                    if f==6:
                        assert not u
                    elif not u:
                        assert center
            tally[center]+=1
            return
        n=100
        for v in positions(points):
            options=by[v]&left
            if not options:
                return
            if options.bit_count()<n:
                selected=options
                n=options.bit_count()
                if n==1:
                    break
        for j in positions(selected):
            for x in lines[j]:
                owner[x]=lines[j]
            visit(points^hits[j],left&~exc[j])
    visit((1<<64)-2,(1<<len(lines))-1)
    print('radical isotropic',b,'rank of sum',f,'radical absent / present',
          tally[False],tally[True])

if __name__=='__main__':
    for b,n in representatives():
        if rank(b)==4 and rank(A^b)>=4:
            check(b)
