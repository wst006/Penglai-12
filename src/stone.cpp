// A field of tilted, eroded ridges. Top and underside have independent profiles.
#include <algorithm>
#include <cstdint>
#include <cmath>
#include <vector>
using namespace std;
using U=uint16_t;
constexpr int B=768,W=B*2,S=W*W;
inline int index3(int x,int y,int z){return (y+64)*S+(z+B)*W+x+B;}
inline float rnd(int i,int j,int seed){
 uint32_t u=i*48712717u+j*1997369u+seed*30023773u;
 u^=u>>16;u*=0x7feb352du;u^=u>>15;u*=0x846ca68bu;u^=u>>16;
 return ((u&65535)-32767.5f)/32768;
}
inline float sm(float u){return u*u*(3-2*u);}
inline float mixf(float a,float b,float u){return a+(b-a)*u;}
inline float noise(float a,float b,int s){
 int i=floor(a),j=floor(b);float u=sm(a-i),v=sm(b-j);
 return mixf(mixf(rnd(i,j,s),rnd(i+1,j,s),u),mixf(rnd(i,j+1,s),rnd(i+1,j+1,s),u),v);
}
struct Slice{float h,dx,dz,r,t;};
// x,z is top centre, base is the tip if sky and nominal foot otherwise.
extern "C" __declspec(dllexport) void rock(U* A,U *pal,int x,int z,int top,int base,int a,int c,int seed,int sky,int ice,int leanX,int leanZ,int sharp){
 int rad=max(a,c);
 vector<Slice> levels;
 float phi=seed%23;
 for(int y=base;y<=top;y++){
  float t=float(y-base)/(top-base),u=1-t;
  float h=sin(t*8+phi);
  float dx=u*leanX+h*sin(t*3.14f)*a*.17f,dz=u*leanZ+sin(t*11-phi)*sin(t*3.14f)*c*.12f;
  float r=sky?.28f+.68f*sqrt(t)+.1f*t:sharp?.08f+.9f*pow(u,.69f):.46f+.56f*u*u+.13f*sin(t*4+phi);
  float ledge=noise(y*.071f,phi,0)*1.25f+noise(y*.21f,phi,4)*.57f;
  r+=ledge/max(9,rad);
  levels.push_back({(float)y,dx,dz,r,t});
 }
 for(int j=max(-B,z-int(c*1.6f)+min(0,leanZ)-4);j<=min(B-1,z+int(c*1.6f)+max(0,leanZ)+4);j++){
 for(int i=max(-B,x-int(a*1.6f)+min(0,leanX)-4);i<=min(B-1,x+int(a*1.6f)+max(0,leanX)+4);i++){
  float u=i-x,v=j-z;
  float p=noise(i*.045f,j*.045f,seed),q=noise(i*.091f,j*.091f,seed+7),f=noise(i*.23f,j*.23f,seed),k=noise(i*.56f,j*.56f,seed);
  float ridge=noise(i*4.f/a,j*4.f/c,seed+12);
  float w=.135f*p+.096f*q+.043f*f+.026f*k+.15f*ridge;
  float contour=hypotf(u/a,v/c);
  float dis=.07f*noise(i*.15f,j*.15f,149);
  float drop=rad*(sky?.10f:.39f)*max(0.f,contour-.07f-w)+min(8.f,rad*.20f)*abs(p+.5f*q+.22f*f);
  int limit=top-int(drop);
  float root= .5f+.5f*noise(i*.105f,j*.105f,seed+13);
  int bottom=sky?base+int((top-base)*(.23f*root+.2f*max(0.f,contour-w)+.045f*f)):base;
  for(auto L:levels){
   int y=int(L.h);
   if(y>limit)break;
   if(y<bottom)continue;
   float dx=(u-L.dx)/a,dz=(v-L.dz)/c;
   float path=dx*dx+dz*dz;
   float edge=L.r+w+dis*sin(y*.16f+q);
   if(path>(edge+.105f)*(edge+.105f))continue;
   if(path>(edge-.12f)*(edge-.12f))edge+=.08f*noise(i*.136f+j*.062f,y*.097f,seed+3)+.024f*rnd(i-j,y,seed);
   if(edge<=0||path>edge*edge) continue;
   int ix=index3(i,y,j);
   float layer=noise(y*.11f+q*.23f+f*.1f,(i+.4f*j)*.041f,33);
   float shade=.62f*p+.23f*q+.24f*f+.11f*k+.37f*layer+.12f*rnd(i+443*j,y,6);
   int m=shade<-.59f?0:shade<-.32f?1:shade<-.12f?2:shade<.24f?3:shade<.43f?4:shade<.68f?5:6;
   if(layer>.76f)m=5;
   if(sky&&L.t<.42f&&q>.36f&&f>.35f)m=k>.2f?7:8;
   A[ix]=pal[m];
  }
 }}
}
// Exposed ledges carry moss, soil, or snow. Each mask is derived after union.
extern "C" __declspec(dllexport) void soil(U* A,U* p,U* ids){
 for(int j=-B+2;j<B-2;j++)for(int i=-B+2;i<B-2;i++){
  for(int y=306;y>=53;y--){
   int n=index3(i,y,j); if(A[n+S]||!ids[A[n]])continue;
   int near=!!A[n-1]+!!A[n+1]+!!A[n+W]+!!A[n-W];
   float r=noise(.094f*i,.084f*j,33)+rnd(i,j,y)*.32f;
   bool ice=ids[A[n]]==2;
   if(near>1||r>.15f){
    A[n]=p[ice?4:(r>.27f?0:r<-.53f?1:2)];
    if(near>=3&&ids[A[n-S]])A[n-S]=p[ice?5:3];
    if(near>1&&r>-.38f&&rnd(i,j,y+4)>.51f&&!ice){
       float g=rnd(i,j,5);
       A[n+S]=p[g>.95?9:g>.81?8:g>.37?7:6];
    }
   }
  }
 }
}

