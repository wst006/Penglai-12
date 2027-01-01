// Conservative grid check: two free voxels, one step up or down, no jumps over gaps.
#include <vector>
#include <cstdint>
#include <cstdio>
#include <algorithm>
using namespace std;
constexpr int W=1536, S=W*W, N=384*S;
extern "C" __declspec(dllexport) void walk(uint16_t* a,uint8_t* type,int start,uint8_t* seen) {
 auto can=[&](int i){return i>S && i<N-S && (type[a[i]]&1) && (type[a[i+S]]&1) && ((type[a[i-S]]&2) || (type[a[i]]&4));};
 vector<int> q{start};seen[start]=1;
 for(int t=0;t<(int)q.size();++t){
    int i=q[t];
    for(int d:{1,-1,W,-W})for(int s:{0,-S,S}){
       int n=i+d+s;
       if(n<=S||n>=N-2*S||seen[n]||!can(n))continue;
       if(s>0&&!(type[a[i+2*S]]&1))continue;
       if(s<0&&!(type[a[n+2*S]]&1))continue;
       seen[n]=1;q.push_back(n);
    }
    if(type[a[i]]&4)for(int d:{-S,S})if(!seen[i+d]&&can(i+d)){q.push_back(i+d);seen[i+d]=1;}
 }
}

