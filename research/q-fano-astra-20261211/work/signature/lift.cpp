#if defined(NDEBUG)
#error Assertions required
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <map>
#include <vector>

using namespace std;
using Word=uint64_t;
using Row=array<Word,17>;
using I=uint16_t;
using U=uint32_t;
struct Image{U blade;I line[3];uint8_t t[3];};
Image geo[1395];
Row basis[1080];
int n;
int top(Word x){return 63-countl_zero(x);}
bool reduce_by_basis(Row& a,bool store){
    int i=16;
    for(;;){
        while(i>=0&&!a[i])--i;
        if(i<0)return true;
        int h=64*i+top(a[i]);
        auto& b=basis[h];
        if(!b[i]){
            if(store){
                copy_n(a.begin(),i+1,b.begin());
                ++n;
            }
            return false;
        }
        for(int j=0;j<=i;j++)a[j]^=b[j];
    }
}
void add(Row& a,int p){a[p>>6]^=1ull<<(p&63);}
int representatives[64][64][4];
int deg[64][64];
Row at(int j){Row t={};for(int i=0;i<3;i++)if(j>>i&1)add(t,3*(j>>3)+i);return t;}

int check(const I *X){
    fill_n(&basis[0],1080,Row{});
    for(auto&r:deg)fill_n(r,64,0);
    Row coord[20]={},dual[15]={};
    n=0;
    for(int j=0;j<360;j++){
        auto& G=geo[X[j]];
        int v[8]={};
        for(int i=1;i<8;i++){
            v[i]=v[i&(i-1)]^G.t[countr_zero(U(i))];
        }
        for(int i=1;i<8;i++)for(int k=1;k<8;k++)if(v[i]<v[k]&&v[k]<(v[i]^v[k])){
            for(int s:{i,k,i^k}){
                int p=v[s],q=min(v[i==s?k:i],v[i==s?k:i]^p);
                assert(deg[p][q]<4);
                representatives[p][q][deg[p][q]++]=8*j+s;
            }
        }
        for(int t=0;t<3;t++){
            for(U u=G.blade;u;u&=u-1)add(coord[countr_zero(u)],3*j+t);
            for(U u=G.line[t];u;u&=u-1)add(dual[countr_zero(u)],3*j+t);
        }
    }
    int count=0;
    for(int i=1;i<64;i++)for(int j=1;j<64;j++)if(deg[i][j]){
        assert(deg[i][j]==4);count++;
        Row a={};
        for(int s:representatives[i][j]){
            auto w=at(s);for(int k=0;k<17;k++)a[k]^=w[k];
        }
        reduce_by_basis(a,true);
    }
    assert(count==1890);
    for(int i=0;i<20;i++)for(int j=0;j<=i;j++)for(auto& d:dual){
        Row t;
        for(int k=0;k<17;k++)t[k]=coord[i][k]&coord[j][k]&d[k];
        reduce_by_basis(t,true);
    }
    // Look for a line and a point on it where all four values must coincide.
    for(int i=1;i<64;i++)for(int j=1;j<64;j++)if(deg[i][j]){
        int *r=representatives[i][j];
        bool ok=true;
        for(int k=1;k<4;k++){
            auto a=at(r[0]),b=at(r[k]);
            for(int t=0;t<17;t++)a[t]^=b[t];
            if(!reduce_by_basis(a,false)){ok=false;break;}
        }
        if(ok)return i*64+j;
    }
    return 0;
}
int plucker_rank(const I *X){
    U d[20]={};int r=0;
    for(int j=0;j<360;j++){
        U m=geo[X[j]].blade;
        while(m){
            int i=top(m);
            if(d[i])m^=d[i];
            else{d[i]=m;r++;break;}
        }
    }
    return r;
}

int main(){
    setbuf(stdout,nullptr);
    FILE*f=fopen("local/geom.bin","rb");assert(f);
    for(auto& g:geo){
        assert(fread(&g.blade,4,1,f)==1);
        assert(fread(g.line,2,3,f)==3);
        assert(fread(g.t,1,3,f)==3);
    }
    assert(fgetc(f)==EOF);fclose(f);
    f=fopen("local/sol.bin","rb");assert(f);
    U num;
    I X[360];
    int total=0;
    map<int,int> stats;int deficient=0;
    while(fread(&num,sizeof(num),1,f)){
        assert(fread(X,2,360,f)==360);
        assert(is_sorted(X,X+360)&&X[359]<1395);
        assert(adjacent_find(X,X+360)==X+360);
        int witness=check(X);
        if(!witness){
            int r=plucker_rank(X);
            printf("spread %u index %d nullity %d rank %d\n",num,total+1,1080-n,r);
            assert(r<20);
            deficient++;
        }
        else stats[1080-n]++;
        ++total;
    }
    fclose(f);
    printf("total %d\n",total);
    for(auto [d,c]:stats)printf("excluded %d %d\n",d,c);
    printf("deficient %d\n",deficient);
    assert(total==753&&deficient==3);
}
