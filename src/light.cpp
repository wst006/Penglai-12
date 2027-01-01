// Multi-source bucket queues. Only initialise skylight at discontinuities.
#include <vector>
#include <algorithm>
#include <cstdint>
using U=uint8_t;
constexpr int W=1536, S=W*W, N=384*S;
extern "C" __declspec(dllexport) void bake(const uint16_t* ids,const U *emit,const U *loss,U *sky,U *lamp,int16_t *height,const U *masks){
 std::vector<int> q[16];
 for(int z=0;z<W;z++)for(int x=0;x<W;x++){
    int col=z*W+x, flags=15;
    bool sun=true;
    for(int k=N-S+col;k>=0;k-=S){
      int id=ids[k]; if(!id && sun){sky[k]=15;continue;}
      if(loss[id])sun=false;
      sky[k]=sun?15:0;
      if(emit[id]){lamp[k]=emit[id];q[emit[id]].push_back(k);}
      int m=flags&masks[id];
      while(m){int a=__builtin_ctz(m);height[col+a*S]=(k/S)+1;m&=m-1;}
      flags&=~masks[id];
      
    }
 }
 auto diffuse=[&](U* arr){
   for(int l=15;l>1;l--){
     for(int i:q[l]){
        if(arr[i]!=l)continue;
        auto upd=[&](int k){
          if(arr[k]>=l-1)return;
          int t=l-std::max(1,(int)loss[ids[k]]);
          if(t>arr[k]){arr[k]=t;if(t>1)q[t].push_back(k);}
        };
        if(i%W)upd(i-1);
        if(i%W<W-1)upd(i+1);
        if(i%S>=W)upd(i-W);
        if(i%S<S-W)upd(i+W);
        if(i>=S)upd(i-S);
        if(i<N-S)upd(i+S);
     }
     q[l].clear();
   }
 };
 diffuse(lamp);
 for(int i=S;i<N-S;i++)if(!sky[i]&&loss[ids[i]]<14&&(sky[i+S]==15||sky[i-1]==15||sky[i+1]==15||sky[i+W]==15||sky[i-W]==15)){
    int v=15-std::max(1,(int)loss[ids[i]]);sky[i]=v;q[v].push_back(i);
 }
 diffuse(sky);
}

