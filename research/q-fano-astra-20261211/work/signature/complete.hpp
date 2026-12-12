struct Chart{
    int n=0;
    W piv[101]={},expr[101]={},coord[101]={};
    W y[1395]={};
    vector<int> rows;
    struct Section{
        int id;
        int d,e;
        I vec[101]={};
        bool ok[32768]={};
        I eval(W x)const{
            int v=0;
            while(x){v^=vec[lo(x)];x&=x-1;}
            return v;
        }
    };
    vector<Section> tests;
    V leaves=0,nodes=0;
    vector<W> data;
    bool collect=true;
    W insert(W x,bool extend){
        W u=x&1;x^=u;
        while(x){
            int i=top(x);
            if(!piv[i]){
                if(!extend)return W(-1);
                coord[++n]=x;
                piv[i]=x;expr[i]=W(1)<<n;
            }
            x^=piv[i];u^=expr[i];
        }
        return u;
    }
    int increase(const Space&S,int l){
        W b[101]; copy_n(piv,101,b);
        int r=0;
        for(int j:star[l]){
            W x=S.y[j]&~W(1);
            while(x){
                int i=top(x);
                if(!b[i]){b[i]=x;r++;break;}
                x^=b[i];
            }
        }
        return r;
    }
    void add(const Space&S,int l){
        rows.push_back(l);
        Section t={}; t.id=l;t.d=n;
        for(int j=0;j<15;j++){
            int p=star[l][j];
            W a=y[p]=insert(S.y[p],true);
            while(a){t.vec[lo(a)]|=1<<j;a&=a-1;}
        }
        t.e=n;
        for(I v:pat[S.mask[l]].allowed)t.ok[v]=true;
        tests.push_back(t);
    }
    void prepare(const Space&S,vector<int> left){
        tests.reserve(left.size());
        while(!left.empty()){
            int choice=0,best=100;
            for(int i=0;i<(int)left.size();i++){
                int d=increase(S,left[i]);
                if(d<best){best=d;choice=i;if(!best)break;}
            }
            add(S,left[choice]);
            left.erase(left.begin()+choice);
        }
    }
    void visit(int i,W x){
        nodes++;
        while(i<(int)tests.size()){
            auto& t=tests[i];
            int m=t.eval(x);
            if(t.d==t.e){
                if(!t.ok[m])return;
                i++;continue;
            }
            for(int j=0;j<1<<(t.e-t.d);j++){
                if(j)m^=t.vec[t.d+1+countr_zero(U(j))];
                if(t.ok[m])visit(i+1,x^(W(j^(j>>1))<<(t.d+1)));
            }
            return;
        }
        leaves++;
        if(collect)data.push_back(x);
    }
};
vector<int> through[64];
void geo(){
    int k=0;
    for(int x=1;x<64;x++)for(int y=x+1;y<64;y++)if(y<(x^y)){
        through[x].push_back(k);through[y].push_back(k);through[x^y].push_back(k++);
    }
}
W pull(W x,W*w){
    W t=x&1;x^=t;
    while(x){t^=w[lo(x)];x&=x-1;}
    return t;
}
int restrict_star(Space&S,Chart&c,W v){
    W b[101]={};
    for(int j=1;j<=c.n;j++){
        W t=c.coord[j]^((v>>j)&1);
        int i=top(t);
        assert(i>0&&!b[i]);b[i]=t;
    }
    W w[101]={1};int d=0;
    for(int i=1;i<=S.n;++i)if(b[i])w[i]=pull(b[i]^(W(1)<<i),w);
    else w[i]=W(1)<<++d;
    S.substitute(w,d);
    return d;
}

V exact(const Space &S,V x,FILE *out,U id){
    int count=0;
    for(int i=0;i<651;i++)if(S.mask[i]!=32767){
        int t=0;
        for(int p:star[i])t+=popcount(V(S.y[p])&x)&1;
        if(t!=4)return 0;
    }
    I selected[360];
    for(int i=0;i<1395;i++)if(popcount(V(S.y[i])&x)&1){
        assert(count<360);selected[count++]=i;
    }
    assert(count==360);
    assert(fwrite(&id,4,1,out)==1);
    assert(fwrite(selected,2,360,out)==360);
    return 1;
}
V brute(const Space&S,FILE *out,U id){
    constexpr int ROWS=12;
    int row[ROWS];int t=0;
    for(int i=0;i<651&&t<ROWS;i++)if(S.mask[i]!=32767)row[t++]=i;
    int n=S.n;
    assert(n<=24);
    int a=n/2,b=n-a;
    using Part=array<I,ROWS>;
    vector<Part> P(1<<a),Q(1<<b);
    for(int j=0;j<ROWS;++j){
        int p=row[j];
        for(int r=0;r<=n;++r){
            U h=0;
            for(int i=0;i<15;i++)h|=U((S.y[star[p][i]]>>r)&1)<<i;
            if(!r)P[0][j]=h;
            else{
                auto& D=r>a?Q:P;
                int step=1<<((r>a?r-a:r)-1);
                for(int u=0;u<step;u++)D[u+step][j]=D[u][j]^h;
            }
        }
    }
    V count=0;
    for(int i=0;i<(1<<a);i++)for(int k=0;k<(1<<b);k++){
        int j=0;
        for(;j<ROWS;j++)if(popcount(U(P[i][j]^Q[k][j]))!=4)break;
        if(j==ROWS){
            V x=1|(i<<1)|(k<<(a+1));
            count+=exact(S,x,out,id);
        }
    }
    return count;
}
