#if defined(NDEBUG)
#error Assertions are required
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <map>
#include <vector>
using namespace std;
using U=uint32_t;
using V=uint64_t;
using W=__uint128_t;
using I=uint16_t;
int hi(V v){return 63-countl_zero(v);}
int lo(W w){return V(w)?countr_zero(V(w)):64+countr_zero(V(w>>64));}
int top(W w){return V(w>>64)?64+hi(V(w>>64)):hi(V(w));}
template<int size>struct Row{
    V data[size];
    int last()const{
        for(int i=size-1;i>=0;--i)if(data[i])return 64*i+hi(data[i]);
        return -1;
    }
    void plus(const Row& r){
        for(int j=0;j<size;j++)data[j]^=r.data[j];
    }
    bool get(int j)const{return data[j>>6]>>(j&63)&1;}
};
Row<5> coef[1395];
Row<22> depend[652];
I star[651][15],solid[651][15];
struct Record{I R,rank,n5,L[21];};
vector<Record> rec;
void read(){
    FILE *f=fopen("local/model.bin","rb");
    assert(f);
    auto get=[&](auto& p){assert(fread(&p,1,sizeof(p),f)==sizeof(p));};
    get(coef);get(depend);get(star);get(solid);
    assert(fgetc(f)==EOF);fclose(f);
    f=fopen("local/star.bin","rb");
    assert(f);rec.resize(131044);
    for(auto&r:rec)get(r);
    assert(fgetc(f)==EOF);fclose(f);
}

struct Pattern{
    vector<I> allowed;
    int var[7];
    vector<U> equation;
};
Pattern pat[32768];
void init(){
    static_assert(sizeof(Record)==48 && endian::native==endian::little);
    for(int m=0;m<32768;m++)if(popcount(U(m))==3){
        auto& R=pat[m];
        for(int s=32767^m;s;s=(s-1)&~m&32767)if(popcount(U(s))==4){
            int v=0;
            for(U g=s|m;g;g&=g-1)v^=1+countr_zero(g);
            if(!v)R.allowed.push_back(s);
        }
        int n=R.allowed.size();
        assert(n==33||n==39);
        V B[64]={};U A[64]={};
        auto insert=[&](V row,U label){
            while(row){
                int k=hi(row);
                if(!B[k]){
                    B[k]=row;A[k]=label;return true;
                }
                row^=B[k];label^=A[k];
            }
            if(label)R.equation.push_back(label);
            return false;
        };
        V col[7]={};
        insert((1ull<<n)-1,1);
        int i=0;
        for(int j=0;j<15;j++){
            V r=0;
            for(int x=0;x<n;x++)r|=V(R.allowed[x]>>j&1)<<x;
            int len=R.equation.size();
            if(insert(r,1u<<(1+i))){
                assert(i<7);
                R.var[i]=j;col[i++]=r;
            }else R.equation.resize(len);
        }
        assert(i==7);
        int p=8;
        for(int j=1;j<7;j++)for(int k=0;k<j;k++)
            insert(col[j]&col[k],1u<<p++);
        assert(R.equation.size()==(n==33?4:1));
    }
}

// An affine parametrization after the 315 exclusions.
struct Space{
    W y[1395];
    int n;
    I mask[651];
    bool bad[1395];
    bool start(const Record& r){
        Row<22> c=depend[0];
        Row<5> B[259]={};
        bool rhs[259]={};
        fill_n(bad,1395,false);
        for(auto i:r.L)c.plus(depend[i+1]);
        for(auto i:r.L)for(auto j:star[i]){
            assert(!bad[j]);bad[j]=true;
            Row<5> x=coef[j];
            bool b=c.get(j);
            while(true){
                int p=x.last();
                if(p<0){if(b)return false;break;}
                if(!B[p].get(p)){B[p]=x;rhs[p]=b;break;}
                x.plus(B[p]);b^=rhs[p];
            }
        }
        W w[259];
        n=0;
        auto eval=[&](const Row<5>& a,int omit){
            W v=0;
            for(int j=0;j<5;j++)for(V s=a.data[j];s;s&=s-1){
                int k=64*j+countr_zero(s);
                if(k!=omit)v^=w[k];
            }
            return v;
        };
        for(int i=0;i<259;i++){
            if(!B[i].get(i)){assert(n<100);w[i]=W(1)<<++n;}
            else w[i]=eval(B[i],i)^rhs[i];
        }
        for(int i=0;i<1395;i++){
            y[i]=eval(coef[i],-1)^c.get(i);
            if(bad[i])assert(!y[i]);
        }
        for(int i=0;i<651;i++){
            int m=0;
            for(int j=0;j<15;j++)if(bad[star[i][j]])m|=1<<j;
            assert(m==32767||popcount(U(m))==3);
            mask[i]=m;
        }
        return true;
    }
    // Substitute the new parametrization into all variables.
    void substitute(const W* w,int free){
        for(W& a:y){
            W v=0;
            while(a){v^=w[lo(a)];a&=a-1;}
            a=v;
        }
        n=free;
    }
};

// Monomial slots 0..n are 1 and the n bits.  Products grouped by larger index.
constexpr int BITS=1+100*101/2,WORDS=(BITS+63)/64;
struct Mon{
    V v[WORDS+2];
    void add(W mask,int offset){
        int i=offset/64,k=offset%64;
        W a=mask<<k;
        v[i]^=V(a);
        v[i+1]^=V(a>>64);
        if(k)v[i+2]^=V(mask>>(128-k));
    }
    W affine(int n)const{
        return (W(v[0])|(W(v[1])<<64))&((W(1)<<(n+1))-1);
    }
    void product(W a,W b,int n){
        W z=(a&b&~W(1))^((a&1)?b:0)^((b&1)?a&~W(1):0);
        add(z,0);
        a&=~W(1);b&=~W(1);
        W rest=a|b;
        while(rest){
            int j=lo(rest);rest&=rest-1;
            if(j>1){
                W s=(((a>>j&1)?b:0)^((b>>j&1)?a:0))&((W(1)<<j)-1);
                add(s,n+(j-1)*(j-2)/2);
            }
        }
    }
};
struct Elimination{
    Mon piv[BITS];
    bool used[BITS];
    int n,len,rank;
    void init(int d){
        n=d;len=(1+n*(n+1)/2+63)/64;rank=0;
        fill_n(used,BITS,false);
    }
    bool push(Mon& t){
        int i=len-1;
        for(;;){
            while(i>=0&&!t.v[i])--i;
            if(i<0)return true;
            int b=hi(t.v[i])+64*i;
            if(!b)return false;
            if(!used[b]){
                used[b]=true;
                copy_n(t.v,i+1,piv[b].v);
                if(!i)piv[b].v[1]=0;
                rank++;return true;
            }
            for(int j=0;j<=i;j++)t.v[j]^=piv[b].v[j];
        }
    }
    int reduce(Space& S){
        W w[103]={1};
        int d=0;
        for(int i=1;i<=n;i++){
            if(!used[i])w[i]=W(1)<<++d;
            else{
                W x=piv[i].affine(n)^(W(1)<<i);
                while(x){w[i]^=w[lo(x)];x&=x-1;}
            }
        }
        if(n!=d)S.substitute(w,d);
        return n-d;
    }
    bool impose(const Pattern& p,const W* y){
        for(U q:p.equation){
            Mon t={};
            W a=q&1;
            for(int i=0;i<7;i++)if(q>>(i+1)&1)a^=y[i];
            t.add(a,0);
            int k=8;
            for(int i=1;i<7;i++)for(int j=0;j<i;j++)
                if(q>>k++&1)t.product(y[i],y[j],n);
            if(!push(t))return false;
        }
        return true;
    }
} elim;


// Pull back all valid affine and quadratic equations on each small row.
bool row_test(Space& S,const I *index,int target,int rmask){
    W piv[101]={};
    int v=0;
    W a[15];
    I image[101]={},coef[15];
    unsigned roots=0;
    for(int i=0;i<15;i++){
        W z=S.y[index[i]];
        roots|=U(z&1)<<i;
        I rep=0;
        W g=z&~W(1);
        while(g){
            int k=top(g);
            if(!piv[k]){
                a[v]=z&~W(1); I d=rep;rep=I(1u<<v++);
                piv[k]=g;image[k]=rep^d;
                break;
            }
            g^=piv[k];rep^=image[k];
        }
        coef[i]=rep;
    }
    I direction[15]={};
    for(int k=0;k<v;k++)for(int i=0;i<15;i++)direction[k]|=((coef[i]>>k)&1u)<<i;
    static int patterns[32768];
    int count=0;
    int h=roots;
    for(int i=0;i<(1<<v);i++){
        if(i)h^=direction[countr_zero(U(i))];
        if(popcount(U(h))!=target)continue;
        if(rmask>=0){
            int a=0;
            for(U t=h|rmask;t;t&=t-1)a^=1+countr_zero(t);
            if(a)continue;
        }
        patterns[count++]=i^(i>>1);
    }
    if(!count)return false;
    // v<=14, with at most 106 monomials. Keep a basis of evaluation rows.
    W B[128]={};
    int rank=0;
    int total=1+v+v*(v-1)/2;
    for(int j=0;j<count;j++){
        U c=patterns[j];
        W row=(c<<1)|1;
        for(U r=c;r;r&=r-1){
            int k=countr_zero(r);
            if(k)row|=W(c&((1u<<k)-1))<<(1+v+k*(k-1)/2);
        }
        while(row){
            int k=top(row);
            if(!B[k]){B[k]=row;rank++;break;}
            row^=B[k];
        }
        if(rank==total)break;
    }
    for(int j=0;j<total;j++)if(!B[j]){
        W x=W(1)<<j;
        for(int k=j+1;k<total;k++)if(B[k]){
            W y=x&B[k];
            if(popcount(V(y)^V(y>>64))&1)x|=W(1)<<k;
        }
        Mon t={};
        W p=x&1;
        for(int i=0;i<v;i++)if((x>>(i+1))&1)p^=a[i];
        t.add(p,0);
        int k=1+v;
        for(int i=1;i<v;i++)for(int j=0;j<i;j++)
            if(x>>k++&1)t.product(a[i],a[j],S.n);
        if(!elim.push(t))return false;
    }
    return true;
}

int close(Space& S,bool refine=true){
    for(;;){
        elim.init(S.n);
        for(int l=0;l<651;l++){
            if(S.mask[l]==32767)continue;
            auto& p=pat[S.mask[l]];
            W y[7];
            for(int j=0;j<7;j++)y[j]=S.y[star[l][p.var[j]]];
            if(!elim.impose(p,y))return -1;
        }
        // On a solid with r spread lines there are 5-r projected planes.
        for(auto& E:solid){
            W prefix=0;int occ=0;
            Mon t={};
            for(int j:E){
                if(S.bad[j])occ++;
                t.product(prefix,S.y[j],S.n);
                prefix^=S.y[j];
            }
            assert(occ%3==0);
            int d=5-occ/3;
            assert(prefix==W(d&1));
            if(d&2)t.v[0]^=1;
            if(!elim.push(t))return -1;
        }
        if(elim.reduce(S)) continue;
        if(!refine)return S.n;
        for(int i=0;i<651;i++)if(S.mask[i]!=32767)
            if(!row_test(S,star[i],4,S.mask[i]))return -1;
        for(auto& E:solid){
            int occ=0;
            for(int j:E)occ+=S.bad[j];
            if(!row_test(S,E,5-occ/3,-1))return -1;
        }
        if(!elim.reduce(S))return S.n;
    }
}

#include "complete.hpp"

// Reconstruct the number of triples in a common solid of spread lines from scratch.
// Here "solid" means vector dimension four.
void verify_catalog(){
    static I count[651][651];
    static int space_id[651][651];
    for(auto&r:space_id)fill_n(r,651,-1);
    for(int l=0;l<651;l++)for(int j=0;j<651;j++){
        int n=0;
        for(int a:star[l])for(int b:solid[j])n+=(a==b);
        assert(n==0||n==3);
        count[l][j]=n==3;
    }
    for(int j=0;j<651;j++){
        vector<int> lines;
        for(int l=0;l<651;l++)if(count[l][j])lines.push_back(l);
        assert(lines.size()==35);
        for(int a:lines)for(int b:lines)if(a<b){
            if(space_id[a][b]==-1)space_id[a][b]=j;
            else space_id[a][b]=-2;
        }
    }
    for(const auto&r:rec){
        int d[651]={};
        for(int i=0;i<21;i++)for(int j=0;j<i;j++){
            int v=space_id[r.L[j]][r.L[i]];
            assert(v>=0);
            d[v]++;
        }
        int n=0,f=0;
        for(int c:d){
            assert(c==0||c==1||c==3||c==6||c==10);
            if(c==3)n++;
            if(c==6)n+=4;
            if(c==10){n+=10;f++;}
        }
        assert(n==r.R&&f==r.n5);
    }
}

int main(){
    setbuf(stdout,nullptr);
    read();init();geo();verify_catalog();
    Space S;
    int high=0;
    vector<int> remaining,branch;
    for(int i=1;i<=131044;i++){
        auto& r=rec.at(i-1);
        if(r.R<30)continue;
        high++;
        if(S.start(r)&&close(S,false)>=0)remaining.push_back(i);
    }
    printf("high %d remaining %zu\n",high,remaining.size());
    assert(high==1143&&remaining.size()==18);
    FILE *out=fopen("local/sol.bin","wb");
    assert(out);
    V total=0;
    for(int i:remaining){
        auto& r=rec[i-1];
        assert(S.start(r));
        int n=close(S);
        if(n>24){branch.push_back(i);continue;}
        V z=n<0?0:brute(S,out,i);
        total+=z;
        printf("case %d dimension %d projected %llu\n",i,n,z);
    }
    // The two larger instances use the same exact star partition.
    reverse(branch.begin(),branch.end());
    for(int i:branch){
        auto& r=rec[i-1];
        assert(S.start(r));
        int n=close(S);
        assert(n>24);
        vector<int> lines;
        for(int l:through[1])if(S.mask[l]!=32767)lines.push_back(l);
        Chart c;c.prepare(S,lines);assert(lines.size()==30);c.visit(0,1);
        map<int,int> hist;
        V z=0;
        for(W assignment:c.data){
            Space T=S;
            restrict_star(T,c,assignment);
            int d=close(T);hist[d]++;
            if(d>=0)z+=brute(T,out,i);
        }
        printf("case %d dimension %d chart %d assignments %zu projected %llu\n",
               i,n,c.n,c.data.size(),z);
        for(auto [d,h]:hist)printf("  remaining dimension %d count %d\n",d,h);
        total+=z;
    }
    assert(fclose(out)==0);
    printf("projected total %llu\n",total);
    assert(total==753);
}
