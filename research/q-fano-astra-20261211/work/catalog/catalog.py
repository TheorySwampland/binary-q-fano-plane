"""Inspect the Pluecker spans of the Topalova PG(5,2) line spread representatives."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256

SOURCE='https://www.moi.math.bas.bg/~svetlana/resPG52allLineSpreads.zip'
ARCHIVE_DIGEST='41913ec9ad4a7c1080f0132a5b2fe4a153609472a9cbc0f79e56b6184fa84585'
ORDER=list(combinations(range(6),2))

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

def kernel(d,n):
    a=[0]
    for j in range(n):
        if j in d:
            continue
        y=1<<j
        for k in sorted(d):
            y|=((d[k]&y).bit_count()&1)<<k
        a+=[x^y for x in a]
    return a

def catalog(archive=Path('local/spread.zip')):
    assert sha256(archive.read_bytes()).hexdigest()==ARCHIVE_DIGEST
    with ZipFile(archive) as z, z.open('resPG52allLineSpreads.txt') as f:
        rows=[int(s.split()[0],2)^((1<<64)-1) for s in [next(f) for _ in range(67)][4:]]
        b=basis(rows)
        assert len(b)==6 and len(set(rows))==63 and 0 not in rows
        vec=[0]+[sum(((x>>i)&1)<<k for k,i in enumerate(sorted(b))) for x in rows]
        assert set(vec)==set(range(64))
        i=0
        for r in f:
            if not r.startswith(b'r '):
                continue
            i+=1
            rank,n1,n2,n3,n4,n5,*L=map(int,r.split()[1:])
            a=tuple(vec[x] for x in L)
            assert len(a)==len(set(a))==63 and 0 not in a
            lines=tuple(zip(a[::3],a[1::3],a[2::3]))
            assert all(x^y==z for x,y,z in lines)
            yield i,rank,(n1,n2,n3,n4,n5),lines
        assert i==131044

def blade(x,y):
    return sum((((x>>i)&(y>>j))^((x>>j)&(y>>i)))%2<<k for k,(i,j) in enumerate(ORDER))

BLADES={(x,y):blade(x,y) for x in range(64) for y in range(64)}
def rank2(a):
    return len(basis(sum(((a&BLADES[1<<i,1<<j]).bit_count()&1)<<j for j in range(6)) for i in range(6)))

def main():
    stat=Counter()
    types=defaultdict(Counter)
    low=[]
    for i,k,n,L in catalog():
        A=basis(BLADES[x,y] for x,y,z in L)
        assert k==len(A)+7
        K=kernel(A,15)
        c=Counter(rank2(h) for h in K[1:])
        assert not c[2]
        stat[(15-len(A),c[6])]+=1
        types[(15-len(A),c[6])][n[-1]]+=1
        if len(A)<=12:
            low.append((i,15-len(A),c[6],n))
    for mode in sorted(stat):
        print(mode,stat[mode],sorted(types[mode].items()))
    print(low)
if __name__=='__main__':
    main()
