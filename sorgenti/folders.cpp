#include "engine.h"
static void folder(std::string nm,std::string sh,int col=0x4f97d8,bool open=false){Scene s;s.name=nm;s.yaw=-24;s.pitch=16;
 s.run=[=](Job&J){const Shp*S=sh.empty()?nullptr:shp(sh);V C=rgb(col);
  render(J,MAP{R r;p=T(rx(p,-7),0,.76f,0);
    F back=ext(mn(rect(p.x,p.y,1,.70f,.05f),rect(p.x+.56f,p.y-.70f,.38f,.13f,.07f)),p.z+.13f,.018f,.012f);r(back,0);
    r(slab(T(rz(p,.6f),.02f,.03f,-.075f),.92f,.70f,.012f,.02f,.004f),1);r(slab(T(rz(p,-.8f),-.01f,.0f,-.03f),.92f,.69f,.012f,.02f,.004f),1);
    V q=T(p,0,-.70f,.05f);q=rx(q,open?28:7);q=T(q,0,.64f,0);F bulge=.03f*(1-q.x*q.x)*(1-q.y*q.y*2);F d=slab(T(q,0,0,bulge),1.0f,.64f,.02f,.05f,.014f);
    if(S&&d<.06f&&q.z>0){F e=S2(S,q.x,q.y+.02f,.44f);d+=.013f*ss(.012f,-.012f,e);}
    r(d*.92f,2);r(ext(rect(p.y+.70f,p.z+.04f,.02f,.10f,.02f),p.x,1.0f,.01f),0);m=r.m;return r.d;},
  SHADE{if(m==1)return paper(p,V{.86f,.86f,.84f});p=T(rx(p,-7),0,.76f,0);V c=C;F n0=noise(V{p.x*3,p.y*160,p.z*30});c=c*(.95f+.08f*n0);
    if(m==0)c=c*.80f;else if(S){V q=T(p,0,-.70f,.05f);q=rx(q,open?28:7);q=T(q,0,.64f,0);F e=S2(S,q.x,q.y+.02f,.44f);c=c*mix(1,.48f,ss(.008f,-.008f,e));}
    Mat M=plas(c,.36f);M.coat=.5f;return M;});};REG()[nm]=s;}
// sheet of paper with a folded corner
static void sheet(std::string nm,std::string dc){Scene s;s.name=nm;s.yaw=-20;s.pitch=12;s.run=[=](Job&J){const Tex*D=tex(dc);
  auto crv=[](V p){p=T(rx(p,-9),0,1.02f,0);p.z+=.075f*p.x*p.x+.05f*ss(-.2f,-1.f,p.y)*0;return p;};const F K=1.30f;
  render(J,MAP{R r;p=crv(p);F cut=(p.x+p.y-K)*.7071f;r(mx(slab(p,.77f,1.0f,.011f,.015f,.004f),cut),0);
     r(mx(slab(T(rz(p,.9f),.012f,0,-.03f),.77f,1.0f,.010f,.015f,.004f),cut-.02f),2);
     F dd=-cut;V q={K-p.y,K-p.x,p.z-.018f-.26f*dd+.25f*dd*dd};F fl=mx(slab(q,.77f,1.0f,.009f,.015f,.004f),cut);fl=mx(fl,-(q.x+q.y-K)*.7071f);r(fl*.9f,1);
     m=r.m;return r.d*.93f;},
   SHADE{V q=crv(p);if(m==0&&n.z>.3f){Mat M=paper(p,smp(D,cl(q.x/.77f,-.998f,.998f),cl(q.y,-.998f,.998f)).c*.90f);M.spec=.8f;M.r=.4f;return M;}return paper(p,V{.84f,.84f,.83f});});};REG()[nm]=s;}
struct FF{FF(){
 folder("folder","");folder("folder-open","",0x4f97d8,true);folder("folder-documents","doc");folder("folder-download","down");folder("folder-music","note");folder("folder-pictures","image");folder("folder-videos","film");
 folder("user-home","home");folder("user-desktop","monitor");folder("folder-templates","template");folder("folder-publicshare","people");folder("folder-remote","globe");folder("folder-recent","clock");folder("folder-favorites","heart");folder("folder-git","branch");folder("folder-games","pad");folder("folder-cloud","cloud");folder("folder-saved-search","gear12");folder("folder-locked","key");
 for(auto k:{"text","blank","word","sheet","slides","draw","pdf","image","audio","video","code","html","script","font","conf","data","iso","unknown","ebook","cert"})sheet(std::string("mime-")+k,std::string("d-")+k);}} ff;
