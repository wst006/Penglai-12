// Independent CPU block renderer used to inspect the generated geometry.
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <thread>
#include <atomic>
using namespace std;
constexpr int N=384*1536*1536;
struct V{
 float x,y,z;
 V operator+(V o)const{return {x+o.x,y+o.y,z+o.z};}
 V operator-(V o)const{return {x-o.x,y-o.y,z-o.z};}
 V operator*(float f)const{return {x*f,y*f,z*f};}
 V operator*(V o)const{return {x*o.x,y*o.y,z*o.z};}
 float dot(V o) const{return x*o.x+y*o.y+z*o.z;}
 V unit()const{return *this*(1.f/sqrtf(dot(*this)));}
};
uint16_t *vox;uint8_t *sky,*lit;
struct Mat { V rgb; int geom; int em; float ax,ay,az,bx,by,bz; }mat[4096];
float hashf(int x,int y,int z){
 uint32_t h=uint32_t(x)*217388701u+uint32_t(y)*73020113u+uint32_t(z)*1274126177u;
 h^=h>>16;h*=0x7feb352du;h^=h>>15;h*=0x846ca68bu;h^=h>>16;return (h&65535)/65535.f;
}
constexpr float DEG=3.14159265359f/180;
V air(V d){return V{95,160,238}+V{150,65,8}*max(0.f,1.f-1.6f*d.y);}
V ray(V p,V d,int bounce=0){
 int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);
 int sx=d.x>0?1:-1,sy=d.y>0?1:-1,sz=d.z>0?1:-1;
 float ax=1.f/max(1e-8f,fabsf(d.x)),ay=1.f/max(1e-8f,fabsf(d.y)),az=1.f/max(1e-8f,fabsf(d.z));
 float X=(sx>0?i+1-p.x:p.x-i)*ax,Y=(sy>0?j+1-p.y:p.y-j)*ay,Z=(sz>0?k+1-p.z:p.z-k)*az;
 int side=1; float t=0;V filter{1,1,1};
 for(int a=0;a<5000;a++){
    if(unsigned(i+768)<1536&&unsigned(k+768)<1536&&unsigned(j+64)<384){
      int idx=(j+64)*2359296+(k+768)*1536+i+768;
      int id=vox[idx];
      Mat &m=mat[id];
      if(id&&m.geom){
        float t0=t;int fs=side;
        if(m.geom==2){
          float lx=(i+(sx>0?m.ax:m.bx)-p.x)*ax*sx,rx=(i+(sx>0?m.bx:m.ax)-p.x)*ax*sx;
          float ly=(j+(sy>0?m.ay:m.by)-p.y)*ay*sy,ry=(j+(sy>0?m.by:m.ay)-p.y)*ay*sy;
          float lz=(k+(sz>0?m.az:m.bz)-p.z)*az*sz,rz=(k+(sz>0?m.bz:m.az)-p.z)*az*sz;
          if(lx>t0){fs=0;t0=lx;}if(ly>t0){fs=1;t0=ly;}if(lz>t0){fs=2;t0=lz;}
          if(t0>min(rx,min(ry,rz))+.0001f)goto pass;
        }
        V pos=p+d*t0;
        if(m.geom==3&&!bounce&&d.y<0){
            V q{d.x+.008f*sinf(pos.z*2+2*pos.x),-d.y+.006f*sinf(5*pos.x+cosf(4*pos.z)),d.z+.013f*sinf(3*pos.z+cosf(pos.x))};
            return V{15,85,127}+ray(pos+V{0,.02f,0},q.unit(),1)*.12f;
        }
        if(m.geom==4){filter=filter*(V{.42f,.27f,.25f}+m.rgb*.003f);goto pass;}
        int n=idx-(side==0?sx:side==1?sy*2359296:sz*1536);
        if(unsigned(n)>=N)n=idx;
        float emit=m.em/15.f;
        float lamp=max(lit[n]/15.f,emit);
        float sunlight=sky[n]/15.f;
        V illum=V{.10f,.08f,.095f}+V{.91f,.89f,.88f}*sunlight+V{1.10f,.86f,.51f}*(lamp*lamp);
        float shade=fs==1?(sy<0?1.08f:.72f):(fs==2?.84f:1);
        float grain=.87f+.14f*hashf(i,j,k)+.12f*hashf(int(16*pos.x),int(16*pos.y),int(16*pos.z));
        V res=m.rgb*illum*(shade*grain);
        if(emit>.01f)res=res+V{200,132,58}*(emit*emit);
        float fog=min(.12f,.00000004f*t*t);
        return (res*(1-fog)+V{204,223,246}*fog)*filter;
      }
    }else if((j>=320&&sy==1)||(j< -64&&sy==-1)||(k< -768&&sz==-1)||(k>=768&&sz==1)||(i< -768&&sx==-1)||(i>=768&&sx==1))break;
    pass:
    if(X<Y&&X<Z){i+=sx;t=X;X+=ax;side=0;}
    else if(Y<Z){j+=sy;t=Y;Y+=ay;side=1;}
    else{k+=sz;t=Z;Z+=az;side=2;}
 }
 return (p.y>320 && d.y<0) ? V{12,38,54} : air(d);
}
extern "C" __declspec(dllexport) void trace(uint16_t *a1,uint8_t *a2,uint8_t *a3,V *pixels,int w,int h,float* cam,const char* filename){ vox=a1;sky=a2;lit=a3; FILE* fp=fopen(filename,"r");int n;
 while(fscanf(fp,"%d",&n)==1){
    Mat& m=mat[n];
    fscanf(fp,"%f%f%f%d%d%f%f%f%f%f%f",&m.rgb.x,&m.rgb.y,&m.rgb.z,&m.geom,&m.em,&m.ax,&m.ay,&m.az,&m.bx,&m.by,&m.bz);
 }
 fclose(fp);
 V p={cam[0],cam[1],cam[2]}; float a=cam[3]*DEG,b=cam[4]*DEG,inv=2*tanf(cam[5]*DEG/2)/h;
 V fwd={cosf(a)*cosf(b),sinf(b),sinf(a)*cosf(b)};
 V right={-sinf(a),0,cosf(a)};
 V up={-cosf(a)*sinf(b),cosf(b),-sinf(a)*sinf(b)};
 atomic<int> next{0};
 vector<thread> ts;
 for(int v=0;v<14;v++)ts.emplace_back([&](){
    while(1){
      int y=next++;if(y>=h)break;
      for(int x=0;x<w;x++){
        V d=(fwd+right*((x+.5f-w*.5f)*inv)+up*((h*.5f-y-.5f)*inv)).unit();
        pixels[y*w+x]=ray(p,d);
      }
    }
 });
 for(auto &t:ts)t.join();
}


