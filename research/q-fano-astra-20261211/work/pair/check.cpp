/*
 * Test the existence of two independent split Cayley annihilators.
 * Coordinates 0..5 for the quotient, 6 for the nucleus.
 * The high 15 bits of a form give its contraction at the nucleus.
 * The low 20 give its restriction to the chosen complement.
 */
#if defined(NDEBUG)
#error This proof requires assertions.
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <set>
#include <utility>
#include <vector>
using namespace std;
using U=uint32_t;
using L=uint64_t;
using W=__uint128_t;
using B=uint8_t;

constexpr U N=1u<<20, MASK=N-1;
constexpr int E=64;
constexpr L F0=(2180ull<<20)+1+(1ull<<19);
constexpr U A=F0>>20;
int pair_id[7][7],triple_id[7][7][7],pi[15],pj[15];
int bit(L x){assert(x);return countr_zero(x);}
int low(W x){assert(x);return L(x)?countr_zero(L(x)):64+countr_zero(L(x>>64));}
int weight(W x){return popcount(L(x))+popcount(L(x>>64));}
bool dot(L x,L y){return (popcount(x&y)&1)!=0;}
template<class T> void pivadd(T *b,T x){
    while(x){int i=low(x); if(b[i]) x^=b[i]; else {b[i]=x;break;}}
}
template<class T> int rank_small(T *b,int n){
    int r=0;for(int i=0;i<n;++i)r+=b[i]!=0;return r;
}

L blade[128][128][7]; // evaluation vector for x, y, unit j
L triv(int x,int y,int z){
    L v=0;
    for(int t=z;t;t&=t-1)v^=blade[x][y][bit(t)];
    return v;
}
int contraction(L f,int x,int y){
    int v=0;
    for(int j=0;j<7;++j)v|=int(dot(f,blade[x][y][j]))<<j;
    return v;
}
int ph[128][128];
U pair_mask[15];
int grad[32768],pf[32768];
void pfaffian(int used,int mask){
    if(used==63){
        for(int b=0;b<32768;b++){
            if((b&mask)==mask)pf[b]^=1;
            for(int t=mask;t;t&=t-1){
                int p=t&-t;if(((mask^p)&b)==(mask^p))grad[b]^=p;
            }
        }
        return;
    }
    int i=bit(63^used); used|=1<<i;
    for(int j=i+1;j<6;j++) if(!(used>>j&1))
        pfaffian(used|(1<<j),mask|(1<<pair_id[i][j]));
}
int rank6(int a){
    U rows[6]={},p[6]={};
    for(int x=a;x;x&=x-1){
        int k=bit(x); rows[pi[k]]|=1<<pj[k];rows[pj[k]]|=1<<pi[k];
    }
    for(int i=0;i<6;++i)pivadd(p,rows[i]);
    return rank_small(p,6);
}
void prep(){
    int k=0;
    for(int i=0;i<6;i++)for(int j=i+1;j<6;j++){
        pi[k]=i;pj[k]=j;pair_id[i][j]=pair_id[j][i]=k;
        pair_mask[k]=(1<<i)|(1<<j);
        k++;
    }
    k=0;
    for(int i=0;i<6;i++)for(int j=i+1;j<6;j++)for(int t=j+1;t<7;t++){
        int d=t==6?20+pair_id[i][j]:k++;
        for(int r:{i,j,t})for(int s:{i,j,t})if(s!=r)
            triple_id[r][s][i+j+t-r-s]=d;
    }
    assert(k==20);
    for(int x=1;x<128;++x)for(int y=1;y<128;++y){
        for(int t=x;t;t&=t-1)for(int s=y;s;s&=s-1){
            int i=bit(t),j=bit(s);
            if(i==j)continue;
            for(int r=0;r<7;r++)if(r!=i&&r!=j)
                blade[x][y][r]^=1ull<<triple_id[i][j][r];
        }
        ph[x][y]=contraction(F0,x,y);
    }
    pfaffian(0,0);
    for(int u=0;u<32768;u++)assert((rank6(u)==6)==bool(pf[u]));
}

// q encoded by the 7 diagonal bits and the mixed terms (pairs in order, then yz)
U qform(L w){
    int b=w>>20;
    U l=0,v=0;
    for(int i=0;i<21;i++){
        int x=i<6?1<<i:pair_mask[i-6];
        U iv=0;
        for(int t=0;t<15;++t)iv|=U(dot(w,triv(x,1<<pi[t],1<<pj[t])))<<t;
        if(i<6)l|=U(dot(grad[b],iv))<<i;
        int val=dot(grad[iv],b);
        if(i>=6)val^=dot(v,pair_mask[i-6]);
        v|=U(val)<<i;
    }
    return (v&63)|(pf[b]<<6)|((v>>6)<<7)|(l<<22);
}
W qmask[28];
W qtable[4][128];
W setq(U q){
    return qtable[0][q&127]^qtable[1][q>>7&127]^qtable[2][q>>14&127]^qtable[3][q>>21];
}
void qmasks(){
    for(int x=1;x<128;x++){
        U r=x;
        for(int k=0;k<15;k++)r|=U((x&pair_mask[k])==pair_mask[k])<<(7+k);
        if(x&64)r|=(x&63)<<22;
        for(int t=r;t;t&=t-1)qmask[bit(t)]|=W(1)<<x;
    }
    for(int k=0;k<4;++k)for(int j=1;j<128;j++)
        qtable[k][j]=qtable[k][j&(j-1)]^qmask[k*7+bit(j)];
    assert(qform(F0)==(64|(A<<7)));
}
bool good(U q){
    U c[7]={},d[7]={};
    for(int mask=q>>7&32767;mask;mask&=mask-1){
        int z=bit(mask);
        c[pi[z]]|=1<<pj[z];c[pj[z]]|=1<<pi[z];
    }
    for(int i=0;i<6;i++)c[i]|=((q>>(i+22))&1u)<<6;
    c[6]=q>>22;
    for(U row:c)pivadd(d,row);
    if(rank_small(d,7)!=6)return false;
    int v=0;
    for(int i=6;i>=0;i--)if(!d[i]||dot(d[i],v))v|=1<<i;
    return (setq(q)>>v)&1;
}
struct MapQ{
    U base,val[20],c[20][20]={};
    explicit MapQ(L w){
        base=qform(w);
        for(int i=0;i<20;i++)val[i]=base^qform(w^(1<<i));
        for(int i=0;i<20;i++)for(int j=0;j<i;j++)
            c[j][i]=c[i][j]=base^val[i]^val[j]^qform(w^(1<<i)^(1<<j));
    }
    void table(vector<U>& out){
        out.resize(N); out[0]=base;
        for(U i=0;i<20;i++){
            U mix=val[i];
            for(U j=0;j<(1u<<i);j++){
                if(j)for(U t=j^(j-1);t;t&=t-1)mix^=c[i][bit(t)];
                out[j+(1u<<i)]=out[j]^mix;
            }
        }
    }
};
U first_derivative(L w){
    // Coefficient of s in q(F0+s w), a quadratic form on V.
    U u=0;
    for(int i=0;i<21;i++){
        int x=i<6?1<<i:pair_mask[i-6];
        U da=0,db=0;
        for(int k=0;k<15;++k){
            L t=triv(x,1<<pi[k],1<<pj[k]);
            da|=U(dot(F0,t))<<k;db|=U(dot(w,t))<<k;
        }
        int r=dot(grad[da],w>>20)^dot(grad[da^db]^grad[da]^grad[db],A);
        if(i>=6)r^=dot(u,pair_mask[i-6]);
        u|=U(r)<<i;
        if(i<6){
            U t=w>>20;
            int l=dot(grad[A],db)^dot(grad[A^t]^grad[A]^grad[t],da);
            u|=U(l)<<(21+i);
        }
    }
    return (u&63)|(dot(grad[A],w>>20)<<6)|((u>>6)<<7);
}

using Mat=array<B,7>;
using Perm=array<B,128>;
Perm extend(const Mat& a){
    Perm p={};
    for(int i=1;i<128;i++){
        p[i]=p[i&(i-1)]^a[bit(i)];
        assert(p[i]);
    }
    return p;
}
vector<Mat> group(){
    vector<Perm> moves;
    for(Mat a:vector<Mat>{{3,2,4,8,24,32,64},{1,6,4,8,16,48,64},
                     {1,2,5,40,16,32,64},{8,16,32,1,2,4,64},{55,75,77,62,89,105,64}}){
        assert(a[6]==E);
        for(int i=0;i<7;i++)for(int j=i+1;j<7;j++)for(int k=j+1;k<7;k++)
            assert(dot(F0,triv(a[i],a[j],a[k]))==dot(F0,triv(1<<i,1<<j,1<<k)));
        moves.push_back(extend(a));
    }
    vector<Mat> q={{1,2,4,8,16,32,64}};
    set<Mat> seen(q.begin(),q.end());
    for(size_t i=0;i<q.size();++i)for(auto& m:moves){
        Mat a;
        for(int j=0;j<7;j++)a[j]=m[q[i][j]];
        if(seen.insert(a).second)q.push_back(a);
    }
    return q;
}
struct Acting{
    U offset;
    U low10[1024],high10[1024];
    Acting(const Mat& t,L f){
        L rows[20];
        for(int i=0;i<6;i++)for(int j=i+1;j<6;j++)for(int k=j+1;k<6;k++)
            rows[triple_id[i][j][k]]=triv(t[i],t[j],t[k]);
        offset=0;
        U d[20]={};
        for(int i=0;i<20;i++){
            offset|=U(dot(f,rows[i]))<<i;
            for(U J=rows[i]&MASK;J;J&=J-1)d[bit(J)]|=1<<i;
        }
        low10[0]=high10[0]=0;
        for(int i=1;i<1024;i++){
            low10[i]=low10[i&(i-1)]^d[bit(i)];
            high10[i]=high10[i&(i-1)]^d[bit(i)+10];
        }
    }
    U operator()(U a)const{return offset^low10[a&1023]^high10[a>>10];}
};

void pair_setup();
void test_pair(L w,W Q,W R,W D);
long long survivors=0;
long long pairs=0;

int main(){
    setbuf(stdout,nullptr);
    prep();qmasks();pair_setup();
    auto G=group();
    assert(G.size()==12096);
    printf("group %zu\n",G.size());
    vector<B> used(32768),seen(N);
    vector<U> q1,q2;
    W F=setq(qform(F0));
    L census=0,kept=0;
    for(U b=1;b<32768;++b){
        if(used[b]||rank6(b)<4||rank6(A^b)<4)continue;
        vector<Acting> H;
        for(auto& s:G){
            U c=0;
            for(int j=0;j<15;j++)
                c|=U(dot(b,triv(s[pi[j]],s[pj[j]],E)>>20))<<j;
            used[c]=used[c^A]=1;
            if(c==b||c==(b^A))H.emplace_back(s,(L(b)<<20)^(c==b?0:F0));
        }
        L w=L(b)<<20;
        MapQ(w).table(q1);
        MapQ(w^F0).table(q2);
        fill(seen.begin(),seen.end(),0);
        U der[20];
        for(int j=0;j<20;j++)der[j]=first_derivative(1<<j);
        U base=first_derivative(w);
        L reps=0,accepted=0,count=0; long long pre=pairs;
        for(U t=0;t<N;t++){
            if(seen[t])continue;
            for(auto& h:H)seen[h(t)]=1;
            assert(seen[t]);
            ++count;
            if((count&255)==1){
                assert(q1[t]==qform(w|t) && q2[t]==qform((w|t)^F0));
            }
            if(!good(q1[t])||!good(q2[t]))continue;
            ++reps;
            W Q=setq(q1[t]),R=setq(q2[t]);
            W Z=F^Q^R;
            U derivative=base;
            for(U j=t;j;j&=j-1)derivative^=der[bit(j)];
            W D=setq(derivative);
            // Choose the first form to maximize its triple-root count.
            // For a binary cubic c(u,v)=a u^3+b u^2 v+c u v^2+d v^3,
            // the three derivatives used here are b, c, a+c.
            W MF=D,MQ=D^Z,MR=F^D^Z;
            int nf=weight(Q&R&~F&~MF);
            int nq=weight(F&R&~Q&~MQ);
            int nr=weight(F&Q&~R&~MR);
            if(nf<max(nq,nr))continue;
            ++accepted;
            test_pair(w|t,Q,R,D);
        }
        assert(all_of(seen.begin(),seen.end(),[](B v){return v;}));
        census+=reps;kept+=accepted;
        printf("b %u stabilizer %zu reps %llu nonsingular %llu retained %llu tested %lld survivors %lld\n",
               b,H.size(),count,reps,accepted,pairs-pre,survivors);
    }
    for(U b=0;b<32768;++b)assert(used[b]||rank6(b)<4||rank6(b^A)<4);
    printf("totals %llu %llu %lld %lld\n",census,kept,pairs,survivors);
    assert(kept==L(pairs) && census==219478 && kept==101389 && !survivors);
}
#include "test.hpp"
