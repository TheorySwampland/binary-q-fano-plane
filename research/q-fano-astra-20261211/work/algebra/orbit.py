"""Switch families for the trace-determinant branch. Standard library only."""
from collections import deque
from itertools import combinations

# F4 = F2[w]/(w^2+w+1), 0,1,w,w+1 encoded as 0,1,2,3.
M = ((0,0,0,0), (0,1,2,3), (0,2,3,1), (0,3,1,2))
R = range(1,64)

def component(x,i):
    return (x >> (2*i)) & 3

def scale(t,x):
    return sum(M[t][component(x,i)] << (2*i) for i in range(3))

def dot(x,y):
    a,b,c = [M[component(x,i)][component(y,i)] for i in range(3)]
    return a^b^c

def wedge(x,y):
    h = 0
    for i,j,k in ((0,1,2),(1,2,0),(2,0,1)):
        a,b,c,d = component(x,j),component(x,k),component(y,j),component(y,k)
        h |= (M[a][d]^M[b][c]) << (2*i)
    return h

point = {x:min(scale(t,x) for t in (1,2,3)) for x in R}
T = sorted(set(point.values()))
F = [(h,a) for h in R for a in T if dot(h,a)==0]
assert len(T)==21 and len(F)==315
support = [sum(1<<x for x in T if x!=a and dot(h,x)==0) for h,a in F]
assert all(s.bit_count()==4 for s in support)

def actions():
    # x_i <- x_i + t*x_j, contragredient h_j <- h_j + t*h_i.
    for i,j,t in [(0,1,1),(1,2,1),(2,0,1),(0,1,2)]:
        def shear(x,i,j):
            return x ^ (M[component(x,j)][t] << (2*i))
        yield [F.index((shear(h,j,i), point[shear(a,i,j)])) for h,a in F]
    def conj(x):
        return sum(M[component(x,i)][component(x,i)] << (2*i) for i in range(3))
    yield [F.index((conj(h),point[conj(a)])) for h,a in F]

def representatives():
    moves = list(actions())
    assert all(sorted(m)==list(range(315)) for m in moves)
    previous = [()]
    # Heredity: deleting one flag leaves a legal family, transport the
    # family so its smaller subfamily equals a stored representative.
    for size in range(1,6):
        candidates = set()
        for rep in previous:
            used = sum(support[j] for j in rep)
            for i,s in enumerate(support):
                if not (s & used):
                    candidates.add(tuple(sorted(rep+(i,))))
        previous = []
        while candidates:
            start = min(candidates)
            queue = deque([start])
            orbit = {start}
            while queue:
                cur = queue.popleft()
                for m in moves:
                    dst = tuple(sorted(m[i] for i in cur))
                    if dst not in orbit:
                        orbit.add(dst)
                        queue.append(dst)
            candidates.difference_update(orbit)
            previous.append(start)
            yield start,len(orbit)

if __name__ == '__main__':
    from collections import Counter
    totals, counts = Counter(), Counter()
    for rep,n in representatives():
        print(rep,n, [F[i] for i in rep])
        totals[len(rep)] += n
        counts[len(rep)] += 1
    print(totals,counts)
