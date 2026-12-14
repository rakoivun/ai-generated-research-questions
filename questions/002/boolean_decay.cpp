#include <cstdint>
#include <vector>
#include <iostream>
#include <iomanip>
#include <cmath>
#include <chrono>
#include <cstdlib>
#include <stdexcept>
#include <limits>
using namespace std;
uint32_t image(uint32_t x, unsigned n, uint32_t mask) {
    uint32_t a=(x>>1)|((x&1)<<(n-1));
    uint32_t b=(x>>2)|((x&3)<<(n-2));
    return (x^(a&b))&mask;
}
void run(unsigned n) {
    const uint32_t N=uint32_t(1)<<n, mask=N-1;
    auto start=chrono::steady_clock::now();
    vector<uint8_t> indegree(N,0);
    for(uint32_t x=0;x<N;++x) {
        auto &degree=indegree[image(x,n,mask)];
        if(degree==numeric_limits<uint8_t>::max())
            throw runtime_error("Indegree exceeds uint8_t capacity");
        ++degree;
    }
    vector<uint32_t> frontier;
    for(uint32_t x=0;x<N;++x) if(!indegree[x]) frontier.push_back(x);
    uint64_t missing=frontier.size(), remaining=N;
    if(!missing) throw runtime_error("Zero initial loss: scaling undefined");
    double eps=double(missing)/N;
    cout<<"START,"<<n<<","<<N<<","<<missing<<","<<setprecision(12)<<eps<<endl;
    uint64_t t=0,half=0; size_t len=frontier.size();
    const double targets[]={0.25,0.5,1,2,4,8};
    const uint64_t numer[]={1,1,1,2,4,8}, denom[]={4,2,1,1,1,1};
    auto checkpoint=[&](size_t k){return numer[k]*N/(denom[k]*missing);};
    size_t j=0;
    while(j<6 && checkpoint(j)==0) {
        cout<<"CURVE,"<<n<<","<<targets[j]<<",0,"<<N<<",1"<<endl; ++j;
    }
    while(len) {
        remaining-=len; ++t;
        if(!half && remaining<=N/2) {half=t; cout<<"HALF,"<<n<<","<<t<<","<<remaining<<","<<t*eps<<endl;}
        while(j<6 && t>=checkpoint(j)) {cout<<"CURVE,"<<n<<","<<targets[j]<<","<<t<<","<<remaining<<","<<double(remaining)/N<<endl; ++j;}
        size_t next=0;
        for(size_t i=0;i<len;++i) {
            uint32_t y=image(frontier[i],n,mask);
            if(--indegree[y]==0) frontier[next++]=y;
        }
        len=next;
    }
    while(j<6) {cout<<"CURVE,"<<n<<","<<targets[j]<<","<<checkpoint(j)<<","<<remaining<<","<<double(remaining)/N<<endl; ++j;}
    cout<<"END,"<<n<<","<<t<<","<<remaining<<","<<double(remaining)/N<<","<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
int main(int argc,char**argv){for(int i=1;i<argc;++i){unsigned n=atoi(argv[i]);if(n<4||n>30||n%2){cerr<<"Use even dimensions between 4 and 30.\n";return 1;}run(n);}}
