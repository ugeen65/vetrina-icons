// Vetrina: a small SDF path tracer for photographic icons. GPL-3.0
#pragma once
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <map>
#include <functional>
#include <algorithm>
typedef float F;
struct V{F x,y,z;};
static inline V operator+(V a,V b){return{a.x+b.x,a.y+b.y,a.z+b.z};}
static inline V operator-(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline V operator-(V a){return{-a.x,-a.y,-a.z};}
static inline V operator*(V a,F s){return{a.x*s,a.y*s,a.z*s};}
static inline V operator*(V a,V b){return{a.x*b.x,a.y*b.y,a.z*b.z};}
static inline F dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static inline F len(V a){return sqrtf(dot(a,a));}
static inline V norm(V a){return a*(1.f/sqrtf(dot(a,a)+1e-20f));}
static inline F l2(F a,F b){return sqrtf(a*a+b*b);}
static inline F mn(F a,F b){return a<b?a:b;}
static inline F mx(F a,F b){return a>b?a:b;}
static inline F cl(F x,F a=0,F b=1){return x<a?a:x>b?b:x;}
static inline F mix(F a,F b,F t){return a+(b-a)*t;}
static inline V mix(V a,V b,F t){return a+(b-a)*t;}
static inline F ss(F a,F b,F x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
static const F PI=3.14159265f;
// ---- transforms (degrees)
#define ROT(name,A,B) static inline V name(V p,F deg){F a=deg*PI/180,c=cosf(a),s=sinf(a);V q=p;q.A=c*p.A+s*p.B;q.B=-s*p.A+c*p.B;return q;}
ROT(rx,y,z) ROT(ry,z,x) ROT(rz,x,y)
static inline V T(V p,F x,F y,F z){return{p.x-x,p.y-y,p.z-z};}
// polar repetition around y axis: returns p folded in sector, n copies
static inline V polar(V p,int n,F off=0){F s=2*PI/n,a=atan2f(p.z,p.x)+off,r=l2(p.x,p.z);a=a-s*roundf(a/s);return{r*cosf(a),p.y,r*sinf(a)};}
static inline F rep(F x,F s,int lo,int hi){return x-s*cl(roundf(x/s),lo,hi);}
// ---- primitives
static inline F box(V p,F a,F b,F c,F r=0.02f){F x=fabsf(p.x)-a+r,y=fabsf(p.y)-b+r,z=fabsf(p.z)-c+r;
  F X=mx(x,0),Y=mx(y,0),Z=mx(z,0);return sqrtf(X*X+Y*Y+Z*Z)+mn(mx(x,mx(y,z)),0)-r;}
static inline F rect(F x,F y,F a,F b,F r){x=fabsf(x)-a+r;y=fabsf(y)-b+r;return l2(mx(x,0),mx(y,0))+mn(mx(x,y),0)-r;}
static inline F ext(F d,F z,F h,F r=0.01f){F x=d+r,y=fabsf(z)-h+r;return mn(mx(x,y),0)+l2(mx(x,0),mx(y,0))-r;}
static inline F slab(V p,F a,F b,F h,F cr,F r=0.02f){return ext(rect(p.x,p.y,a,b,cr),p.z,h,r);} // rounded rect in xy, thickness z
static inline F flat(V p,F a,F c,F h,F cr,F r=0.02f){return ext(rect(p.x,p.z,a,c,cr),p.y,h,r);} // rounded rect in xz, thickness y
static inline F cyl(V p,F R,F h,F r=0.02f){return ext(l2(p.x,p.z)-R,p.y,h,r);}
static inline F cylz(V p,F R,F h,F r=0.02f){return ext(l2(p.x,p.y)-R,p.z,h,r);}
static inline F cylx(V p,F R,F h,F r=0.02f){return ext(l2(p.y,p.z)-R,p.x,h,r);}
static inline F sph(V p,F R){return len(p)-R;}
static inline F ell(V p,F a,F b,F c){V q={p.x/a,p.y/b,p.z/c},g={q.x/a,q.y/b,q.z/c};F k=len(q),m=len(g);return k*(k-1)/(m+1e-6f);}
static inline F cap(V p,V a,V b,F r){V pa=p-a,ba=b-a;F h=cl(dot(pa,ba)/dot(ba,ba));return len(pa-ba*h)-r;}
static inline F tor(V p,F R,F r){return l2(l2(p.x,p.z)-R,p.y)-r;}
static inline F torz(V p,F R,F r){return l2(l2(p.x,p.y)-R,p.z)-r;}
static inline F cone(V p,F r1,F r2,F h,F r=0.01f){ // capped cone along y, r1 bottom r2 top, half height h
  F q=l2(p.x,p.z),k=(r2-r1)/(2*h),R=r1+(p.y+h)*k;F d=(q-R)/sqrtf(1+k*k);return ext(d,p.y,h,r);}
static inline F smin(F a,F b,F k){F h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;}
static inline F smax(F a,F b,F k){return -smin(-a,-b,k);}
static inline F shell(F d,F t){return fabsf(d)-t;}
struct R{F d=1e9;int m=0;inline void operator()(F x,int k){if(x<d){d=x;m=k;}}};
// ---- noise
static inline F h3(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;return ((h^(h>>16))&0xffffff)/16777215.f;}
static inline F noise(V p){int x=floorf(p.x),y=floorf(p.y),z=floorf(p.z);F a=p.x-x,b=p.y-y,c=p.z-z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
  return mix(mix(mix(h3(x,y,z),h3(x+1,y,z),a),mix(h3(x,y+1,z),h3(x+1,y+1,z),a),b),mix(mix(h3(x,y,z+1),h3(x+1,y,z+1),a),mix(h3(x,y+1,z+1),h3(x+1,y+1,z+1),a),b),c);}
static inline F fbm(V p){return .5f*noise(p)+.25f*noise(p*2.03f)+.125f*noise(p*4.1f)+.125f*noise(p*8.3f);}
// ---- textures (RGBA8 decals, float SDF shapes)
struct Tex{int w=0,h=0;std::vector<uint8_t> d;};
struct Shp{int n=0;std::vector<float> d;};
extern F lin[256];
extern std::string AS;
static Tex* tex(const std::string&n){static std::map<std::string,Tex*> C;auto&t=C[n];if(t)return t;t=new Tex;FILE*f=fopen((AS+n+".tex").c_str(),"rb");if(!f){fprintf(stderr,"missing tex %s\n",n.c_str());exit(1);}
  int s[2];if(fread(s,4,2,f)!=2)exit(1);t->w=s[0];t->h=s[1];t->d.resize(s[0]*s[1]*4);if(!fread(t->d.data(),1,t->d.size(),f))exit(1);fclose(f);return t;}
static Shp* shp(const std::string&n){static std::map<std::string,Shp*> C;auto&t=C[n];if(t)return t;t=new Shp;FILE*f=fopen((AS+n+".shp").c_str(),"rb");if(!f){fprintf(stderr,"missing shp %s\n",n.c_str());exit(1);}
  if(fread(&t->n,4,1,f)!=1)exit(1);t->d.resize(t->n*t->n);if(!fread(t->d.data(),4,t->d.size(),f))exit(1);fclose(f);return t;}
struct C4{V c;F a;};
// u,v in [-1,1], v up
static inline C4 smp(const Tex*t,F u,F v){if(fabsf(u)>=1||fabsf(v)>=1)return{{0,0,0},0};
  F X=(u*.5f+.5f)*t->w-.5f,Y=(.5f-v*.5f)*t->h-.5f;int x=floorf(X),y=floorf(Y);F fx=X-x,fy=Y-y;V c={0,0,0};F a=0;
  for(int j=0;j<2;j++)for(int i=0;i<2;i++){int xx=std::min(std::max(x+i,0),t->w-1),yy=std::min(std::max(y+j,0),t->h-1);const uint8_t*q=&t->d[(yy*t->w+xx)*4];
    F w=(i?fx:1-fx)*(j?fy:1-fy)*q[3]/255.f;c=c+V{lin[q[0]],lin[q[1]],lin[q[2]]}*w;a+=w;}
  if(a>1e-4f)c=c*(1/a);return{c,a};}
static inline V over(V b,C4 t){return mix(b,t.c,t.a);}
// signed distance of a shape drawn in [-1,1]^2, scaled by s
static inline F S2(const Shp*t,F x,F y,F s){F u=x/s,v=y/s,cu=cl(u,-.99f,.99f),cv=cl(v,-.99f,.99f);
  F X=(cu*.5f+.5f)*t->n-.5f,Y=(.5f-cv*.5f)*t->n-.5f;int x0=X,y0=Y;x0=std::min(std::max(x0,0),t->n-2);y0=std::min(std::max(y0,0),t->n-2);F fx=X-x0,fy=Y-y0;const float*q=&t->d[y0*t->n+x0];
  F d=mix(mix(q[0],q[1],fx),mix(q[t->n],q[t->n+1],fx),fy);return (d+l2(u-cu,v-cv))*s;}
// ---- materials
struct Mat{V a={.8f,.8f,.8f};F r=.5f;F m=0;F spec=1;F coat=0;F glass=0;V ab={0,0,0};V e={0,0,0};V b={0,0,0};};
static inline V rgb(int h){return{lin[(h>>16)&255],lin[(h>>8)&255],lin[h&255]};}
static inline Mat plas(V c,F r=.25f){Mat m;m.a=c;m.r=r;return m;}
static inline Mat gloss(V c){Mat m;m.a=c;m.r=.45f;m.coat=1;return m;}
static inline Mat matte(V c,F r=.85f){Mat m;m.a=c;m.r=r;m.spec=.5f;return m;}
static inline Mat metal(V c,F r=.2f){Mat m;m.a=c;m.r=r;m.m=1;return m;}
static inline Mat glass(V ab,F r=0){Mat m;m.glass=1;m.ab=ab;m.r=r;m.a={.95f,.95f,.95f};return m;}
static inline Mat emit(V e,V a={.02f,.02f,.02f}){Mat m;m.a=a;m.e=e;m.r=.3f;m.coat=1;return m;}
static inline Mat alu(V p,int axis=0){ // brushed aluminium, streaks along axis
  V q=axis==0?V{p.x*3,p.y*140,p.z*140}:axis==1?V{p.x*140,p.y*3,p.z*140}:V{p.x*140,p.y*140,p.z*3};F n=noise(q)*.6f+noise(q*.37f)*.4f;
  Mat m=metal(V{.80f,.81f,.83f}*(.88f+.2f*n),.26f);F k=(n-.5f)*.07f;m.b=axis==0?V{0,k,k}:axis==1?V{k,0,k}:V{k,k,0};return m;}
static inline Mat wood(V p,V c1,V c2,F s=1){V q=p*s;F w=fbm(V{q.x*1.2f,q.y*6,q.z*6});F g=.5f+.5f*sinf((q.y*5+q.z*7+w*9)*3.f);F f=noise(V{q.x*5,q.y*90,q.z*90});
  Mat m;m.a=mix(c1,c2,cl(g*.65f+f*.35f));m.r=.38f;m.coat=.6f;return m;}
static inline Mat leather(V p,V c){F n=noise(p*42),n2=noise(p*42+V{.3f,0,0}),n3=noise(p*42+V{0,.3f,0});Mat m;m.a=c*(.75f+.4f*n);m.r=.42f;m.b=V{(n2-n)*1.1f,(n3-n)*1.1f,(n3-n)*.5f};return m;}
static inline Mat paper(V p,V c){F n=noise(p*60);Mat m=matte(c*(.96f+.05f*n));m.spec=.25f;return m;}
static inline V led(V c,F s){return c*s;}
// ---- scene registry
struct Scene{std::string name;F yaw=-28,pitch=20;uint64_t glass=0;F step=1;F floor=0;bool noshadow=false;std::function<void(struct Job&)> run;};
struct Job{int W,spp;const Scene*s;std::vector<float> px,al,nr;};
std::map<std::string,Scene>& REG();
struct Rng{uint32_t s;inline F operator()(){s^=s<<13;s^=s>>17;s^=s<<5;return (s>>8)*(1.f/16777216.f);}};
// ---- studio
static const V KD=norm(V{-.62f,1.05f,.62f});
static inline V sky(V d,bool withKey){
  F u=d.y;V c=mix(V{.50f,.51f,.53f},V{.62f,.65f,.70f},ss(-.1f,.9f,u));
  c=c*(1-.62f*ss(.30f,.05f,fabsf(u-.22f))*ss(-.2f,.5f,-d.z*0+d.x+.1f)); // dark band on the right for contrast
  if(u<0)c=mix(c,V{.40f,.40f,.41f},ss(0,-.15f,u));
  // overhead softbox
  if(d.y>.05f){F x=d.x/d.y,z=d.z/d.y;F b=ss(.12f,0,rect(x+.1f,z-.05f,.95f,.55f,.1f));c=c+V{2.6f,2.6f,2.6f}*b;}
  if(d.z<-.1f&&d.y>0){F y=-d.y/d.z,x=-d.x/d.z;F w=ss(.18f,0,rect(x+.15f,y-.95f,1.0f,.62f,.1f));c=c+V{1.5f,1.52f,1.56f}*(w*(.35f+.65f*ss(.9f,-1.0f,x)));}
  // tall strip at the right back, window at the left
  if(d.x>.05f){F y=d.y/d.x,z=d.z/d.x;c=c+V{1.5f,1.55f,1.65f}*ss(.08f,0,rect(z-.35f,y-.55f,.22f,.75f,.05f));}
  if(d.x<-.05f){F y=-d.y/d.x,z=-d.z/d.x;c=c+V{1.9f,1.87f,1.8f}*ss(.08f,0,rect(z-.55f,y-.7f,.5f,.55f,.05f));}
  if(withKey){F k=dot(d,KD);if(k>.7f){static const V kt=norm(cross(V{0,1,0},KD)),kb=cross(KD,kt);F a=dot(d,kt)/k,b=dot(d,kb)/k;F w=ss(.03f,0,rect(a,b,.40f,.30f,.04f));w*=1-.85f*ss(.022f,.012f,fabsf(a));c=c+V{13,12.8f,12.4f}*w;}}
  return c;}
static inline void basis(V n,V&t,V&b){t=fabsf(n.x)>.7f?norm(cross(n,V{0,1,0})):norm(cross(n,V{1,0,0}));b=cross(n,t);}
template<class TM,class TS>void render(Job&J,TM map,TS shade){
  const Scene&s=*J.s;int W=J.W;J.px.assign(W*W*4,0);J.al.assign(W*W*3,0);J.nr.assign(W*W*3,0);
  auto isG=[&](int m){return (s.glass>>m)&1;};
  // bounds
  V lo={9,9,9},hi={-9,-9,-9};{const int N=56;F c=6.4f/N;for(int i=0;i<N;i++)for(int j=0;j<N;j++)for(int k=0;k<N;k++){V p={-3.2f+(i+.5f)*c,-.6f+(j+.5f)*c,-3.2f+(k+.5f)*c};int m;
     if(map(p,m)<c*.95f){lo={mn(lo.x,p.x-c),mn(lo.y,p.y-c),mn(lo.z,p.z-c)};hi={mx(hi.x,p.x+c),mx(hi.y,p.y+c),mx(hi.z,p.z+c)};}}}
  lo=lo-V{.02f,.02f,.02f};hi=hi+V{.02f,.02f,.02f};
  auto bb=[&](V o,V d,F&t0,F&t1){t0=0;t1=1e9;F O[3]={o.x,o.y,o.z},D[3]={d.x,d.y,d.z},A[3]={lo.x,lo.y,lo.z},B[3]={hi.x,hi.y,hi.z};
    for(int i=0;i<3;i++){F iv=1/(fabsf(D[i])<1e-7f?1e-7f:D[i]);F a=(A[i]-O[i])*iv,b=(B[i]-O[i])*iv;if(a>b)std::swap(a,b);t0=mx(t0,a);t1=mn(t1,b);}return t0<t1;};
  auto march=[&](V o,V d,F&t,int&m)->bool{F t0,t1;if(!bb(o,d,t0,t1))return false;t=t0;for(int i=0;i<220;i++){F h=map(o+d*t,m);if(h<.00035f*(1+t*.1f))return true;t+=h*s.step;if(t>t1)return false;}return map(o+d*t,m)<.01f;};
  auto shadow=[&](V o,V d)->F{F t0,t1;if(!bb(o,d,t0,t1))return 1;F t=t0,tr=1;bool in=false;for(int i=0;i<150;i++){int m;F h=map(o+d*t,m);if(h<.0006f){if(isG(m)){if(!in){tr*=.72f;in=true;}h=mx(fabsf(h),.012f);}else return 0;}else in=false;t+=h*s.step;if(t>t1)return tr;}return tr;};
  auto grad=[&](V p){const F e=.0009f;int m;F a=map(p+V{e,-e,-e},m),b=map(p+V{-e,-e,e},m),c=map(p+V{-e,e,-e},m),d=map(p+V{e,e,e},m);return norm(V{a-b-c+d,-a-b+c+d,-a+b-c+d});};
  V tgt=(lo+hi)*.5f;F yw=s.yaw*PI/180,pt=s.pitch*PI/180;V fw=-V{sinf(yw)*cosf(pt),sinf(pt),cosf(yw)*cosf(pt)};V eye=tgt-fw*11.f;V rt=norm(cross(fw,V{0,1,0})),up=cross(rt,fw);
  F cx=0,cy=0,sc=.36f;
  auto ray=[&](F u,F v){return norm(fw+rt*(cx+u*sc)+up*(cy+v*sc));};
  { // auto framing
    const int N=200;F x0=9,x1=-9,y0=9,y1=-9;for(int j=0;j<N;j++)for(int i=0;i<N;i++){F u=(i+.5f)/N*2-1,v=(j+.5f)/N*2-1,t;int m;if(march(eye,ray(u,v),t,m)){x0=mn(x0,u);x1=mx(x1,u);y0=mn(y0,v);y1=mx(y1,v);}}
    F S=sc;F w=(x1-x0)*S/2,h=(y1-y0)*S/2;F ns=mx(w*1.10f,h*1.09f)+.003f;cx=(x0+x1)*S/2+ns*.015f;cy=(y0+y1)*S/2-ns*.025f;sc=ns;}
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<W;y++)for(int x=0;x<W;x++){Rng R0{(uint32_t)(x*73856093u^y*19349663u^0x9e3779b9u)|1u};for(int i=0;i<6;i++)R0();
    V acc={0,0,0},aa={0,0,0},an={0,0,0};F al=0;int n=J.spp,empty=0;
    for(int k=0;k<n;k++){
      if(k==6&&empty==6){n=6;break;}
      int g=(int)ceilf(sqrtf((F)n));F jx=((k%g)+R0())/g,jy=(((k/g)%g)+R0())/g;
      F u=(x+jx)/W*2-1,v=1-(y+jy)/W*2;V o=eye,d=ray(u,v);V thr={1,1,1},L={0,0,0};bool prim=true,specp=true,viaG=false;F A=1;bool done=false;
      for(int b=0,nb=s.glass?14:7;b<nb&&!done;b++){F t;int m;
        bool hit=march(o,d,t,m);F tf=d.y<-1e-4f?(s.floor-o.y)/d.y:1e9f;
        if(!hit||tf<t){ // floor or sky
          if(prim){A=0;if(tf<60&&!s.noshadow){V p=o+d*tf;F kv,ev;{V tt,bt;basis(KD,tt,bt);F r=sqrtf(R0())*.24f,ph=6.2832f*R0();V l=norm(KD+tt*(r*cosf(ph))+bt*(r*sinf(ph)));kv=shadow(p+V{0,.002f,0},l);
              F r1=sqrtf(R0()),p1=6.2832f*R0();ev=shadow(p+V{0,.002f,0},norm(V{r1*cosf(p1),sqrtf(mx(0,1-r1*r1))+.01f,r1*sinf(p1)}));}
              F ed=mn(mn(u+1,1-u),mn(v+1,1-v));A=.74f*(1-(.42f*kv+.58f*ev))*ss(0,.22f,ed);if(kv>.99f&&ev>.99f)empty++;}else empty++;}
          else if(viaG){A=.5f;L=L+thr*V{.96f,.97f,.99f}*A;}
          else if(tf<1e8f&&d.y<0){V p=o+d*tf;F ao=.55f+.45f*ss(0,1.4f,l2(p.x,p.z)-.4f);L=L+thr*V{.62f,.62f,.63f}*ao;}
          else L=L+thr*sky(d,specp);
          done=true;break;}
        V p=o+d*t,n0=grad(p);Mat M=shade(m,p,n0);V N=n0;if(M.b.x||M.b.y||M.b.z)N=norm(n0+M.b);
        if(dot(N,d)>0)N=norm(N-d*(1.02f*dot(N,d)));
        if(prim){aa=aa+(M.glass>0?V{.9f,.9f,.9f}:M.a+M.e*.5f);an=an+n0;}
        L=L+thr*M.e;F c0=-dot(N,d);
        auto refl=[&](F r){V h=N;if(r>.01f){F al2=r*r;al2*=al2;F u1=R0(),ph=6.2832f*R0();F ct=sqrtf((1-u1)/(1+(al2-1)*u1)),st=sqrtf(mx(0,1-ct*ct));V tt,bt;basis(N,tt,bt);h=norm(tt*(st*cosf(ph))+bt*(st*sinf(ph))+N*ct);}
          V q=d-h*(2*dot(d,h));if(dot(q,n0)<=0)q=norm(q-n0*(2*dot(q,n0)));return q;};
        if(M.glass>0){
          F f=.04f+.96f*powf(1-cl(c0),5);
          if(R0()<f){d=refl(M.r);o=p+n0*.0025f;specp=true;if(prim)prim=false;continue;}
          // refract in, walk inside, refract out
          F eta=1/1.38f;V nn=N;if(M.r>0){nn=norm(N+V{R0()-.5f,R0()-.5f,R0()-.5f}*M.r);}F c=-dot(nn,d),k2=1-eta*eta*(1-c*c);V di=norm(d*eta+nn*(eta*c-sqrtf(mx(k2,0))));V pi=p-n0*.004f;bool out=false;F path=0;
          for(int q=0;q<4;q++){F ti=.004f;int mi=m;bool op=false;for(int i=0;i<90;i++){F h=map(pi+di*ti,mi);if(!isG(mi)&&h<.002f){op=true;break;}if(h>-.0006f)break;ti+=mx(-h,.0015f);}
            path+=ti;pi=pi+di*ti;if(op){d=di;o=pi-di*.004f;out=true;break;}
            V ni=grad(pi);F ci=dot(ni,di),k3=1-1.38f*1.38f*(1-ci*ci);if(k3>0){d=norm(di*1.38f+ni*(sqrtf(k3)-1.38f*ci));o=pi+ni*.004f;out=true;break;}di=norm(di-ni*(2*ci));pi=pi-ni*.004f;}
          thr=thr*V{expf(-M.ab.x*path),expf(-M.ab.y*path),expf(-M.ab.z*path)};if(!out){o=pi+di*.01f;d=di;}specp=true;viaG=viaG||prim;prim=false;continue;}
        prim=false;viaG=false;
        if(M.coat>0){F f=(.04f+.96f*powf(1-cl(c0),5))*M.coat;if(R0()<f){d=refl(.03f);o=p+n0*.002f;specp=true;continue;}}
        if(M.m>.5f){V fr=M.a+(V{1,1,1}-M.a)*powf(1-cl(c0),5);thr=thr*fr;d=refl(M.r);o=p+n0*.002f;specp=true;}
        else{F f=(.04f+.96f*powf(1-cl(c0),5)*(1-M.r*.8f))*M.spec;if(R0()<f){d=refl(M.r);o=p+n0*.002f;specp=true;continue;}
          thr=thr*M.a;o=p+n0*.002f;
          V tt,bt;basis(KD,tt,bt);F r=sqrtf(R0())*.24f,ph=6.2832f*R0();V l=norm(KD+tt*(r*cosf(ph))+bt*(r*sinf(ph)));F nl=dot(N,l);if(nl>0&&dot(n0,l)>0){F sh=shadow(o,l);L=L+thr*V{1.02f,1.0f,.96f}*(nl*.95f*sh);}
          basis(N,tt,bt);F r1=sqrtf(R0()),p1=6.2832f*R0();d=norm(tt*(r1*cosf(p1))+bt*(r1*sinf(p1))+N*sqrtf(mx(0,1-r1*r1)));if(dot(d,n0)<=0)d=norm(d-n0*(2.02f*dot(d,n0)));specp=false;}
        if(b>=2){F q=cl(mx(thr.x,mx(thr.y,thr.z)),.05f,1);if(R0()>q)done=true;else thr=thr*(1/q);}
      }
      L={mn(L.x,4),mn(L.y,5),mn(L.z,5)};acc=acc+L;al+=A;}
    F q=1.f/n;float*P=&J.px[(y*W+x)*4];P[0]=acc.x*q;P[1]=acc.y*q;P[2]=acc.z*q;P[3]=al*q;
    float*Q=&J.al[(y*W+x)*3];Q[0]=aa.x*q;Q[1]=aa.y*q;Q[2]=aa.z*q;Q=&J.nr[(y*W+x)*3];Q[0]=an.x*q;Q[1]=an.y*q;Q[2]=an.z*q;}
}
struct Reg{Reg(Scene s){REG()[s.name]=s;}};
static inline Mat WH(F k=.63f){return gloss(V{k,k,k*1.01f});}
static inline Mat BK(F k=.022f){Mat m=gloss(V{k,k,k*1.1f});m.r=.35f;return m;}
static inline Mat CH(F r=.06f){return metal(V{.86f,.87f,.89f},r);}
static inline Mat BR(F r=.18f){return metal(V{.90f,.66f,.30f},r);}
static inline Mat RUB(F k=.03f){return matte(V{k,k,k},.7f);}
static inline Mat scr(V c,F k=1.05f){return emit(c*k);}
static inline F keys(V p,F c,int nx,int ny,F h,bool sp=true){int hx=nx/2,hy=ny/2;F z=cl(roundf(p.z/c),-hy,hy);if(sp&&z==hy&&fabsf(p.x)<3.5f*c)return box(V{p.x,p.y,p.z-z*c},c*3.41f,h,c*.41f,c*.12f);
  return box(V{rep(p.x,c,-hx,hx),p.y,p.z-z*c},c*.41f,h,c*.41f,c*.12f);}
// ICON(id,"name",yaw,pitch,glassmask,step){setup}{map}{shade}
#define MAP [=](V p,int&m)->float
#define SHADE [=](int m,V p,V n)->Mat
#define ICON(id,nm,yw,pt,gl,...) static Reg ic_##id([]{Scene s;s.name=nm;s.yaw=yw;s.pitch=pt;s.glass=gl;s.run=[](Job&J){__VA_ARGS__};return s;}());
