from basis import *
from collections import defaultdict
S=defaultdict(list);stats=Counter()
for e in E4:S[sig(e)].append(e)
T=sorted(S)
for a in T:
    if not a:continue
    for b in T:
        if b<=a or a^b<=b:continue
        for c in T:
            if c<=b or c^a<=c or c^b<=c or c^a^b<=c:continue
            X=[a,b,c,a^b,a^c,b^c,a^b^c]
            h=14-(a|b|c).bit_count()
            stats[h]+=1
print(stats)
def first(f):
    rem=(1<<28)-1
    sel=[S[a]for a in f]
    def rec(V,m,R):
        if not m:return R
        cur=min(m,key=lambda i:len(V[i]))
        if not V[cur]:return
        for e in V[cur]:
            W=[([v for v in x if not v&e] if i in m else [])for i,x in enumerate(V)]
            a=rec(W,m-{cur},R+[e])
            if a:return a
    return rec(sel,set(range(7)),[])
