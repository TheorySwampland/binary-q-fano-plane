"""Lightweight checks of the retained projection stream. No search or solver."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import gzip
import struct
from project import add, planes, plane, det, combinations, write_geometry

def main():
    here=Path('record/projection.bin.gz')
    raw=gzip.decompress(here.read_bytes())
    expected={b:a for a,b in (t.split() for t in Path('digest.txt').read_text().splitlines())}
    assert sha256(raw).hexdigest()==expected['local/sol.bin']
    out=Path('local/archive')
    out.mkdir(exist_ok=True,parents=True)
    write_geometry(out/'geom.bin')
    assert sha256((out/'geom.bin').read_bytes()).hexdigest()==expected['local/geom.bin']
    blades=[sum(det(t,*a)<<i for i,a in enumerate(combinations(range(6),3)))for t in planes]
    incidences=[]
    for t in planes:
        pts=plane(t)
        incidences.append([(a,b) for a,b in combinations(pts,2) if b<a^b])
        assert len(incidences[-1])==7
    counts=Counter()
    seen=set()
    low=[]
    for j,(s,*planeset) in enumerate(struct.iter_unpack('<I360H',raw),1):
        assert planeset==sorted(set(planeset))
        tag=(s,tuple(planeset))
        assert tag not in seen
        seen.add(tag)
        B={}
        C=Counter()
        for i in planeset:
            add(B,blades[i])
            C.update(incidences[i])
        assert len(C)==630 and set(C.values())=={4}
        missing=[(a,b,a^b)for a,b in combinations(range(1,64),2) if b<a^b and (a,b) not in C]
        assert len(missing)==21 and len(set().union(*map(set,missing)))==63
        counts[s,len(B)]+=1
        if len(B)<20:
            low.append((j,s,len(B)))
    assert len(seen)==753 and low==[(450,40,19),(575,40,19),(682,40,19)]
    print('distinct projections',len(seen))
    print('rank-deficient cases (index, spread, rank)',low)
    for k in sorted(counts):print(*k,counts[k])
    (out/'sol.bin').write_bytes(raw)

if __name__=='__main__':
    main()
