// A point of the 63-point quadric has three incident singular lines.
// An extension of line i is encoded by 5 bits representing a vector mod i.
#include <bitset>
struct Line{
    int a,b;
    int v[32],col[128];
    W linear[128]; // pullbacks of linear tests on the canonical representatives
} line[63];
struct Pencil{
    int x,idx[3],center;
    B ok[32768];
} pen[63];

W expand[315];
void pair_setup(){
    W F=setq(qform(F0));
    int n=0;
    for(int i=1;i<128;i++)for(int j=i+1;j<128;j++)if(j<(i^j)&&!ph[i][j]){
        assert(n<63); Line& m=line[n++];
        m.a=i; m.b=j;
        int k=0;
        for(int x=0;x<128;x++)if(x<=min({x^i,x^j,x^i^j})){
            assert(k<32);
            m.v[k]=x;
            for(int t:{x,x^i,x^j,x^i^j})m.col[t]=k;
            ++k;
        }
        assert(k==32);
        for(int x=0;x<32;x++)for(int y=0;y<32;y++)
            assert(m.v[x^y]==(m.v[x]^m.v[y]));
    }
    assert(n==63); n=0;
    bitset<315> row[315];
    for(int x=1;x<128;x++)if(!(F>>x&1)){
        Pencil &p=pen[n++];p.x=x;
        int d=0;
        for(int i=0;i<63;i++){
            auto &m=line[i];
            if(!m.col[x])p.idx[d++]=i;
        }
        assert(d==3);
        for(int t=1;t<128;++t){
            bool good=true;
            for(int i:p.idx)
                if(dot(line[i].a,t)||dot(line[i].b,t))good=false;
            if(!good)continue;
            bitset<315> r;
            for(int i:p.idx)for(int k=0;k<5;k++)
                if(dot(line[i].v[1<<k],t))r.set(5*i+k);
            for(int i=0;i<315;i++)if(r[i]){
                if(row[i].none()){row[i]=r;break;}
                r^=row[i];
            }
        }
        int ct=0;
        for(int t=0;t<32768;t++){
            int y[3];
            bool nz=true;
            for(int j=0;j<3;j++){
                int v=line[p.idx[j]].v[(t>>(5*j))&31];
                y[j]=v;
                if(!v)nz=false;
            }
            if(!nz||ph[x][y[0]^y[1]^y[2]])continue;
            int z=0;
            for(int v:y)z+=!ph[x][v];
            if(z==3){
                assert(p.center==0); p.center=t;
            }else if(z||dot(ph[x][y[0]],y[1]))continue;
            p.ok[t]=1;ct++;
        }
        assert(p.center && ct==721);
    }
    assert(n==63);
    int k=0;
    for(int i=314;i>=0;--i){
        if(row[i].none()){
            expand[i]=W(1)<<k++;
        }else{
            for(int j=i+1;j<315;j++)if(row[i][j])expand[i]^=expand[j];
        }
    }
    assert(k==92);
    for(int i=0;i<63;++i)for(int t=0;t<128;t++)for(int j=0;j<5;j++)
        if(dot(line[i].v[1<<j],t))line[i].linear[t]^=expand[5*i+j];
    printf("singular lines 63 pencil dimension %d\n",k);
}

// Incremental affine system, with bit 0 reserved for the constant term.
// Pivot columns are the highest numbered variables occurring in each row.
struct System{
    W row[93]={};
    int rank=0;
    int changed[93];
    static int top(W r){return L(r>>64)?127-countl_zero(L(r>>64)):63-countl_zero(L(r));}
    bool add(W v,int c=0){
        W r=(v<<1)|c;
        while(r>1){
            int p=top(r);
            if(!row[p]){
                changed[rank++]=p;
                row[p]=r;
                return true;
            }
            r^=row[p];
        }
        return !r;
    }
    void restore(int n){
        while(rank>n)row[changed[--rank]]=0;
    }
    // For each variable express its value in the d=92-rank free bits and the constant.
    void restrict_to(W out[93])const{
        out[0]=1;
        int d=0;
        for(int j=1;j<=92;j++){
            if(!row[j])out[j]=W(1)<<++d;
            else{
                W a=row[j]^(W(1)<<j),x=0;
                while(a){x^=out[low(a)];a&=a-1;}
                out[j]=x;
            }
        }
        assert(d==92-rank);
    }
};

W sub(W a,const W *f){
    W b=0;
    while(a){b^=f[low(a)+1];a&=a-1;}
    return b;
}

struct Fast{
    L row[64]={};
    int changed[64],rank=0,d;
    bool add(L v,int c=0){
        L r=v^c;
        while(r>1){
            int i=63-countl_zero(r);
            if(!row[i]){
                row[i]=r;changed[rank++]=i;
                return true;
            }
            r^=row[i];
        }
        return !r;
    }
    void restore(int r){
        while(rank>r)row[changed[--rank]]=0;
    }
    int solutions(L *x)const{
        // columns of the affine map from the remaining parameters
        int n=0;
        x[0]=1;
        for(int i=1;i<=d;i++)if(!row[i])x[++n]=1ull<<i;
        for(int i=1;i<=d;i++)if(row[i])
            for(int j=0;j<=n;j++)if(dot(x[j],row[i]))x[j]|=1ull<<i;
        assert(n==d-rank);return n;
    }
};

struct Task{
    L label[315];
    unsigned short target[63][64];
    int branch[63],n=0,order[63];
    L gate[63];
    Fast S;
    L form;
    long long found=0;

    int evaluate(int i,L x){
        U u=0;
        while(x){u^=target[i][bit(x)];x&=x-1;}
        return u;
    }
    bool direct(L s,int a=0){
        for(int i=a;i<63;i++)if(!pen[order[i]].ok[evaluate(order[i],s)])return false;
        return true;
    }
    void report(L s){
        if(!found){
            printf("surviving %llu ",form);
            for(int j=0;j<63;j++){
                int v=0;
                for(int t=0;t<5;t++)v|=dot(s,label[5*j+t])<<t;
                printf("%c",v<10?'0'+v:'a'+v-10);
            }
            printf("\n");
        }
        found++;
    }
    void scan(){
        // Exhaust every remaining assignment. The first few pencils are tested by
        // tabulating either half of the variables separately.
        L x[64],hi[1024],lo[1024];
        int k=S.solutions(x);
        if(k<7){
            L v=x[0];
            for(int i=0;i<(1<<k);i++){
                if(i)v^=x[1+bit(i)];
                if(direct(v)){report(v);return;}
            }
            return;
        }
        if(k>20){
            int r=S.rank;
            int i=bit(x[k]>>1);
            // x[k] is nonzero, and setting any nonzero coefficient fixes one bit.
            for(int c=0;c<2;c++){
                bool ok=S.add(2ull<<i,c);
                assert(ok&&S.rank==r+1);
                scan();
                S.restore(r);
                if(found)return;
            }
            return;
        }
        const int first=6;
        unsigned short p[1024][first],q[1024][first];
        int a=k/2,b=k-a;
        lo[0]=x[0];hi[0]=0;
        for(int i=0;i<first;i++){
            p[0][i]=evaluate(order[i],lo[0]);
            q[0][i]=0;
        }
        for(int j=0;j<k;j++){
            int m=1<<(j<a?j:j-a);
            auto f=j<a?p:q;
            auto h=j<a?lo:hi;
            for(int u=0;u<m;++u)h[m+u]=h[u]^x[j+1];
            for(int i=0;i<first;i++){
                int v=evaluate(order[i],x[j+1]);
                for(int u=0;u<m;++u)f[m+u][i]=f[u][i]^v;
            }
        }
        for(int i=0;i<(1<<a);i++)for(int j=0;j<(1<<b);j++){
            int h=0;
            for(;h<first;++h)if(!pen[order[h]].ok[p[i][h]^q[j][h]])break;
            if(h==first&&direct(lo[i]^hi[j],first)){
                report(lo[i]^hi[j]);return;
            }
        }
    }
    void solve(int t){
        if(t==n||S.d-S.rank<=6){scan();return;}
        int x=branch[t],r=S.rank;
        // A zero gate forces the entire radical plane as the owner.
        if(S.add(gate[t],0)){
            bool ok=true;
            for(int j=0;j<3&&ok;j++)for(int k=0;k<5;k++)
                if(!S.add(label[5*pen[x].idx[j]+k],(pen[x].center>>(5*j+k))&1)){
                    ok=false;break;
                }
            if(ok)solve(t+1);
        }
        S.restore(r);
        if(!found&&S.add(gate[t],1))solve(t+1);
        S.restore(r);
    }
};
void test_pair(L w,W Q,W R,W D){
    ++pairs;
    System S;
    Task T;
    T.form=w;
    int Y[4][63],yn[4]={};
    W gate[63];
    int h[63];
    for(int j=0;j<63;j++){
        auto& m=line[j];
        h[j]=contraction(w,m.a,m.b);
        bool ok=S.add(m.linear[h[j]]);assert(ok);
    }
    for(int j=0;j<63;j++){
        auto& p=pen[j];
        int x=p.x;
        int i=p.idx[0],i2=p.idx[1];
        int y=line[i2].a==x?line[i2].b:line[i2].a;
        const int f=int((Q>>x)&1)+int((R>>x)&1);
        bool dr=dot(y,h[i]);
        assert(dr==bool((D>>x)&1));
        W u=line[i].linear[h[i2]];
        if(!dr&&f==2){
            bool ok=S.add(u);assert(ok);
            Y[3][yn[3]++]=j;
        }else if(!dr&&f==1){
            gate[T.n]=u;T.branch[T.n++]=j;
            Y[1][yn[1]++]=j;
        }else{
            int a=f==1?0:2;
            Y[a][yn[a]++]=j;
        }
    }
    int n=0;
    for(int j=0;j<4;j++)for(int k=0;k<yn[j];k++)T.order[n++]=Y[j][k];
    assert(n==63);
    W s[93];S.restrict_to(s);
    int d=92-S.rank;assert(d<63);
    T.S.d=d;
    for(int k=0;k<T.n;k++)T.gate[k]=L(sub(gate[k],s));
    for(int i=0;i<63;i++){
        L v=0;
        for(int k=0;k<5;k++){
            T.label[5*i+k]=L(sub(expand[5*i+k],s));
            v|=T.label[5*i+k];
        }
        if(!v)return;
    }
    for(int j=0;j<63;j++){
        auto& p=pen[j];
        fill(T.target[j],T.target[j]+d+1,0);
        for(int y=0;y<3;y++)for(int k=0;k<5;k++)
            for(L v=T.label[5*p.idx[y]+k];v;v&=v-1)
                T.target[j][bit(v)]|=1<<(5*y+k);
    }
    T.solve(0);
    if(T.found)survivors++;
}
