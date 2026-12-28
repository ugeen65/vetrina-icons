#include "engine.h"
F lin[256];
std::string AS="../assets/";
std::map<std::string,Scene>& REG(){static std::map<std::string,Scene> r;return r;}
static void denoise(Job&J){int W=J.W;std::vector<float> src=J.px,dst=J.px;
  for(int pass=0;pass<3;pass++){int st=1<<pass;
    #pragma omp parallel for
    for(int y=0;y<W;y++)for(int x=0;x<W;x++){int i=y*W+x;float s[4]={0,0,0,0},w=0;const float*c=&src[i*4];float a0=J.px[i*4+3];
      for(int b=-2;b<=2;b++)for(int a=-2;a<=2;a++){int X=x+a*st,Y=y+b*st;if(X<0||Y<0||X>=W||Y>=W)continue;int j=Y*W+X;const float*q=&src[j*4];
        float da=0,dn=0,dc=0;for(int k=0;k<3;k++){float t=J.al[i*3+k]-J.al[j*3+k];da+=t*t;t=J.nr[i*3+k]-J.nr[j*3+k];dn+=t*t;t=sqrtf(c[k]+.02f)-sqrtf(q[k]+.02f);dc+=t*t;}
        float obj=(fabsf(J.nr[i*3])+fabsf(J.nr[i*3+1])+fabsf(J.nr[i*3+2]))>.01f,ob2=(fabsf(J.nr[j*3])+fabsf(J.nr[j*3+1])+fabsf(J.nr[j*3+2]))>.01f;if(obj!=ob2)continue;
        float g=expf(-(a*a+b*b)*.35f)*expf(-da*900-dn*(obj?60:0)-dc*(pass?500:180)-(q[3]-c[3])*(q[3]-c[3])*(obj?400:40));for(int k=0;k<4;k++)s[k]+=q[k]*g;w+=g;}
      for(int k=0;k<4;k++)dst[i*4+k]=s[k]/w;(void)a0;}
    src=dst;}
  J.px=dst;}
int main(int c,char**v){for(int i=0;i<256;i++){float x=i/255.f;lin[i]=x<.04045f?x/12.92f:powf((x+.055f)/1.055f,2.4f);}
  if(c<2){for(auto&k:REG())puts(k.first.c_str());return 0;}
  int W=atoi(v[1]),spp=atoi(v[2]);
  for(int i=3;i<c;i++){auto it=REG().find(v[i]);if(it==REG().end()){fprintf(stderr,"no %s\n",v[i]);continue;}
    Job J;J.W=W;J.spp=spp;J.s=&it->second;it->second.run(J);denoise(J);
    std::vector<uint8_t> o(W*W*4);for(int k=0;k<W*W;k++){float a=J.px[k*4+3];for(int q=0;q<3;q++){float x=a>1e-3f?J.px[k*4+q]/a:0;x*=.84f;if(x>.62f)x=.62f+.38f*(1-expf(-(x-.62f)/.38f));x=x<.0031308f?x*12.92f:1.055f*powf(x,1/2.4f)-.055f;x=cl(x);x=mix(x,x*x*(3-2*x),.24f);o[k*4+q]=(uint8_t)(cl(x)*255+.5f);}o[k*4+3]=(uint8_t)(cl(a)*255+.5f);}
    FILE*f=fopen((std::string("../raw/")+v[i]+".rgba").c_str(),"wb");fwrite(o.data(),1,o.size(),f);fclose(f);}
}
