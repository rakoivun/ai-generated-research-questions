#include <cstdint>
#include <vector>
#include <iostream>
#include <iomanip>
#include <cmath>
#include <chrono>
#include <cstdlib>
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
    for(uint32_t x=0;x<N;++x) ++indegree[image(x,n,mask)];
    vector<uint32_t> frontier;
    for(uint32_t x=0;x<N;++x) if(!indegree[x]) frontier.push_back(x);
    uint64_t missing=frontier.size(), remaining=N;
    double eps=double(missing)/N;
    cout<<"START,"<<n<<","<<N<<","<<missing<<","<<setprecision(12)<<eps<<endl;
    uint64_t t=0,half=0; size_t len=frontier.size();
    const double targets[]={0.25,0.5,1,2,4,8}; size_t j=0;
    while(len) {
        remaining-=len; ++t;
        if(!half && remaining<=N/2) {half=t; cout<<"HALF,"<<n<<","<<t<<","<<remaining<<","<<t*eps<<endl;}
        while(j<6 && t>=uint64_t(floor(targets[j]/eps))) {cout<<"CURVE,"<<n<<","<<targets[j]<<","<<t<<","<<remaining<<","<<double(remaining)/N<<endl; ++j;}
        size_t next=0;
        for(size_t i=0;i<len;++i) {
            uint32_t y=image(frontier[i],n,mask);
            if(--indegree[y]==0) frontier[next++]=y;
        }
        len=next;
    }
    while(j<6) {cout<<"CURVE,"<<n<<","<<targets[j]<<","<<uint64_t(floor(targets[j]/eps))<<","<<remaining<<","<<double(remaining)/N<<endl; ++j;}
    cout<<"END,"<<n<<","<<t<<","<<remaining<<","<<double(remaining)/N<<","<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
int main(int argc,char**argv){for(int i=1;i<argc;++i){unsigned n=atoi(argv[i]);if(n<4||n>30)return 1;run(n);}}
