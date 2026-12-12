"""Generate and check the 32 trace-determinant lift instances."""
from itertools import combinations
from pathlib import Path
import argparse, gzip, hashlib, io, resource, subprocess, tempfile
from orbit import R, F, T, point, dot, wedge, representatives

def lines(A):
    for x,y in combinations(A,2):
        if y < (x^y):
            yield (x,y,x^y)

def planes():
    for x,y in combinations(R,2):
        if y > (x^y):
            continue
        for z in range(y+1,64):
            if z < min(x^z,y^z,x^y^z):
                yield tuple(sorted((x,y,z,x^y,x^z,y^z,x^y^z)))

def lift(U,t):
    x,y,z = U[0],U[1],next(a for a in U if a not in (U[0],U[1],U[0]^U[1]))
    x ^= (t&1)<<6
    y ^= (t&2)<<5
    z ^= (t&4)<<4
    return tuple(sorted((x,y,z,x^y,x^z,y^z,x^y^z)))

all_lines = tuple(lines(R))
star = {a:tuple(i for i in R if point[i]==a) for a in T}
all_planes = tuple(planes())
original = {U for U in all_planes if dot(wedge(U[0],U[1]),U[-1])==1}
assert (len(all_lines),len(all_planes),len(original))==(651,1395,360)
all_full = set(lines(range(1,128)))
assert len(all_full)==2667

def geometry(rep):
    S = set(star.values())
    C = set(original)
    for i in rep:
        h,a = F[i]
        new = {L for L in all_lines if wedge(*L[:2])==h and not set(L).intersection(star[a])}
        old = {star[b] for b in T if b!=a and dot(h,b)==0}
        assert len(new)==len(old)==4
        assert set().union(*new)==set().union(*old)
        assert old<=S
        S.difference_update(old)
        S.update(new)
        remove = {U for U in original if any(set(L)<=set(U) for L in new)}
        add = {tuple(sorted((*A,y,*(x^y for x in A)))) for A in old for y in R if dot(h,y)==1}
        assert len(add)==len(remove)==16 and remove<=C and add.isdisjoint(C)
        C.difference_update(remove)
        C.update(add)
    assert len(C)==360 and len(S)==21 and set().union(*S)==set(R)
    return sorted(S),sorted(C)

def original_cnf(rep):
    S,C = geometry(rep)
    covered = {L for A in S for L in lines(sorted((*A,64,*(x+64 for x in A))))}
    assert len(covered)==147
    rows = {L:[] for L in sorted(all_full - covered)}
    sets = []
    for i,U in enumerate(C):
        choices = [8*i+t+1 for t in range(8)]
        sets.append(choices)
        for t,num in enumerate(choices):
            for L in lines(lift(U,t)):
                rows[L].append(num)
    sets.extend(rows.values())
    assert len(sets)==2880 and all(len(X)==len(set(X))==8 for X in sets)
    j = next(j for j,W in enumerate(C) if set(W).isdisjoint(C[0]))
    buf = io.StringIO()
    buf.write('p cnf 2880 83522\n')
    for X in sets:
        buf.write(' '.join(map(str,X))+' 0\n')
        for a,b in combinations(X,2):
            buf.write(f'-{a} -{b} 0\n')
    buf.write(f'1 0\n{8*j+1} 0\n')
    return buf.getvalue().encode()

def cnf(rep):
    if len(rep)==1:
        return original_cnf(rep)
    S,C = geometry(rep)
    rows = {(L,x):[] for L in all_lines if L not in S for x in L}
    buf = io.StringIO()
    buf.write('p cnf 2520 25214\n')
    for i,U in enumerate(C):
        nums = {x:7*i+j+1 for j,x in enumerate(U)}
        for L in lines(U):
            a,b,c = (nums[x] for x in L)
            buf.write(f'-{a} -{b} -{c} 0\n-{a} {b} {c} 0\n{a} -{b} {c} 0\n{a} {b} -{c} 0\n')
            for x in L:
                rows[L,x].append(nums[x])
    for r in rows.values():
        assert len(set(r))==len(r)==4
        for a,b,c in combinations(r,3):
            buf.write(f'-{a} -{b} -{c} 0\n{a} {b} {c} 0\n')
    j = next(j for j,W in enumerate(C) if set(W).isdisjoint(C[0]))
    for k in (0,j):
        for x in range(7):
            buf.write(f'-{7*k+x+1} 0\n')
    return buf.getvalue().encode()

def digest(b):
    return hashlib.sha256(b).hexdigest()

def cpu():
    return sum(sum(resource.getrusage(who)[:2]) for who in (resource.RUSAGE_SELF,resource.RUSAGE_CHILDREN))

def checked(cmd,code,token):
    p = subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    if p.returncode!=code or token not in p.stdout.splitlines():
        raise RuntimeError((cmd,p.returncode,p.stdout[-1200:]))

def run(rep,mode,folder):
    start = cpu()
    prefix = '-'.join(map(str,rep))
    archive = folder/(prefix+'.drat.gz')
    data = cnf(rep)
    with tempfile.TemporaryDirectory(dir='.') as d:
        f,r,c = (Path(d)/x for x in ('in.cnf','raw.drat','core.drat'))
        f.write_bytes(data)
        if mode=='solve':
            if archive.exists():
                raise FileExistsError(archive)
            checked(['cadical','-q','-t','16',f,r],20,b's UNSATISFIABLE')
            checked(['drat-trim',f,r,'-C','-l',c],0,b's VERIFIED')
        else:
            c.write_bytes(gzip.decompress(archive.read_bytes()))
        checked(['drat-trim',f,c],0,b's VERIFIED')
        proof = c.read_bytes()
        if mode=='solve':
            archive.write_bytes(gzip.compress(proof,compresslevel=5,mtime=0))
    return (prefix,digest(data),digest(proof),len(proof),round(cpu()-start,3))

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode',choices=['solve','verify'])
    parser.add_argument('--start',type=int,default=1)
    parser.add_argument('--end',type=int,default=32)
    parser.add_argument('--folder',type=Path,default=Path('certificate'))
    args = parser.parse_args()
    args.folder.mkdir(exist_ok=True)
    for j,(rep,n) in enumerate(representatives(),1):
        if j>args.end: break
        if args.start<=j:
            print(j,n,*run(rep,args.mode,args.folder),round(cpu(),3),flush=True)
