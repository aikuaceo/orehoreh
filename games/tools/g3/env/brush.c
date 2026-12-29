// 붓 흉내 엔진: 붓털 한 올 한 올이 길을 따라 물감을 남긴다. 파이썬(brush.py)에서 ctypes 로 부른다.
//   gcc -O2 -shared -fPIC -o libbrush.so brush.c -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct { float width, opacity, dry, streak, cvar, taper0, taper1, edge, wob, press, load, soft; int mode, wrap; uint32_t seed; } Par;
static uint32_t rs; static inline float rf(void){ rs^=rs<<13; rs^=rs>>17; rs^=rs<<5; return (rs&0xffffff)/16777216.0f; }
static float *M=0,*V=0; static int32_t *TL=0; static size_t cap=0;
static inline float sm(float a,float b,float x){ float t=(x-a)/(b-a); if(t<0)t=0; if(t>1)t=1; return t*t*(3-2*t); }
static float vn1(const float*g,int n,float x){ int i=(int)floorf(x); float f=x-i; f=f*f*(3-2*f); int a=((i%n)+n)%n,b=(a+1)%n; return g[a]+(g[b]-g[a])*f; }
// c: w*h*4 (r,g,b,a) , pts: n*2, col: 4 (rgb + 두 번째 색 섞임용 밝기 폭)
void bs_stroke(float*c,int w,int h,const float*pts,int n,const float*col,const Par*P){
  size_t N=(size_t)w*h; if(N>cap){ free(M);free(V);free(TL); M=calloc(N,4); V=calloc(N,4); TL=malloc(N*4); cap=N; }
  rs=P->seed*2654435761u+12345u; if(!rs) rs=1; for(int i=0;i<6;i++) rf();
  float L=0; for(int i=1;i<n;i++) L+=hypotf(pts[i*2]-pts[i*2-2],pts[i*2+1]-pts[i*2-1]); if(L<.5f) L=.5f;
  int nb=(int)ceilf(P->width*1.35f)+1; if(nb<2) nb=2; if(nb>512) nb=512; float ld[512],br[512],ph[512],off[512],jx[512]; float g1[64],g2[64]; for(int i=0;i<64;i++){ g1[i]=rf(); g2[i]=rf(); }
  float run=rf()*50; for(int j=0;j<nb;j++){ float u=(j+.5f)/nb*2-1; float a=vn1(g1,64,run+j*.23f)*.65f+rf()*.35f; ld[j]=P->load*(1-P->streak*a)*(1-.25f*u*u*P->streak); br[j]=(vn1(g2,64,run*1.7f+j*.31f)-.5f)*2*P->cvar+(rf()-.5f)*P->cvar*.7f; ph[j]=rf()*64; off[j]=u; jx[j]=(rf()-.5f)*.9f/nb*2; }
  float gw[64]; for(int i=0;i<64;i++) gw[i]=rf()-.5f; size_t nt=0; float s=0; int seg=0; float sl=0,seglen=hypotf(pts[2]-pts[0],pts[3]-pts[1]); float step=.55f; float tx0=0,ty0=0;
  for(s=0;s<=L;s+=step){ while(seg<n-2&&s-sl>seglen){ sl+=seglen; seg++; seglen=hypotf(pts[seg*2+2]-pts[seg*2],pts[seg*2+3]-pts[seg*2+1]); } float t=seglen>1e-5f?(s-sl)/seglen:0; if(t>1)t=1; float x=pts[seg*2]+(pts[seg*2+2]-pts[seg*2])*t,y=pts[seg*2+1]+(pts[seg*2+3]-pts[seg*2+1])*t; float dx=pts[seg*2+2]-pts[seg*2],dy=pts[seg*2+3]-pts[seg*2+1]; float d=hypotf(dx,dy)+1e-6f; dx/=d; dy/=d; if(s==0){tx0=dx;ty0=dy;} else { tx0+=(dx-tx0)*.12f; ty0+=(dy-ty0)*.12f; } d=hypotf(tx0,ty0)+1e-6f; float nx=-ty0/d,ny=tx0/d; float q=s/L;
    float ww=P->width*.5f*(P->taper0>0?powf(sm(0,P->taper0,q),.6f):1)*(P->taper1>0?powf(sm(0,P->taper1,1-q),.75f):1)*(1+P->press*(vn1(gw,64,s*.02f+3)*2)); float wb=vn1(gw,64,s*.035f+20)*2*P->wob; x+=nx*wb; y+=ny*wb;
    for(int j=0;j<nb;j++){ float u=off[j]+jx[j]; float a=ld[j]-P->dry*q*(.6f+.8f*vn1(g1,64,ph[j]+s*.03f)); a+= (vn1(g2,64,ph[j]+s*.11f)-.5f)*P->streak*.9f; a=sm(0,P->soft>0?P->soft:.25f,a); float e=1-fabsf(u); if(P->edge>0){ a*=1+P->edge*(1-sm(0,.35f,e)); } a*=sm(0,.16f,e+.04f); a*=P->opacity; if(a<=.003f) continue; if(a>1)a=1; float px=x+nx*u*ww,py=y+ny*u*ww; int ix=(int)floorf(px),iy=(int)floorf(py); float fx=px-ix,fy=py-iy;
      for(int k=0;k<4;k++){ int X=ix+(k&1),Y=iy+(k>>1); float wt=((k&1)?fx:1-fx)*((k>>1)?fy:1-fy); if(P->wrap&1) X=((X%w)+w)%w; else if(X<0||X>=w) continue; if(P->wrap&2) Y=((Y%h)+h)%h; else if(Y<0||Y>=h) continue; size_t id=(size_t)Y*w+X; float m=a*(wt>.5f?1:wt*2); if(M[id]==0){ TL[nt++]=(int32_t)id; V[id]=br[j]; M[id]=m; } else { V[id]+=(br[j]-V[id])*.35f; if(m>M[id]) M[id]=m; } } } }
  for(size_t k=0;k<nt;k++){ int32_t id=TL[k]; float m=M[id],v=V[id]; M[id]=0; float*p=c+(size_t)id*4; if(P->mode==1){ for(int q=0;q<3;q++) p[q]*=1-m*(1-col[q]*(1+v)); } else if(P->mode==2){ for(int q=0;q<3;q++) p[q]+=m*col[q]*(1+v); } else if(P->mode==3){ p[3]*=1-m; } else { float a0=p[3],a1=m+a0*(1-m); for(int q=0;q<3;q++){ float cc=col[q]*(1+v)+v*.12f; p[q]=a1>1e-5f?(cc*m+p[q]*a0*(1-m))/a1:cc; } p[3]=a1; } }
}
// 여러 획을 한 번에: pts 는 이어 붙인 점, cnt 는 획마다 점 수
void bs_many(float*c,int w,int h,const float*pts,const int32_t*cnt,const float*col,const Par*P,int ns){ size_t o=0; for(int i=0;i<ns;i++){ bs_stroke(c,w,h,pts+o*2,cnt[i],col+i*4,P+i); o+=cnt[i]; } }
// 이어지는 값 잡음 (타일)
void bs_noise(float*o,int w,int h,int fx,int fy,uint32_t seed){ rs=seed*2654435761u+1u; if(!rs)rs=1; float*g=malloc(sizeof(float)*fx*fy); for(int i=0;i<fx*fy;i++){ rf(); g[i]=rf(); } for(int y=0;y<h;y++) for(int x=0;x<w;x++){ float X=(float)x*fx/w,Y=(float)y*fy/h; int ix=(int)X,iy=(int)Y; float a=X-ix,b=Y-iy; a=a*a*a*(a*(a*6-15)+10); b=b*b*b*(b*(b*6-15)+10); int x1=(ix+1)%fx,y1=(iy+1)%fy; float p=g[iy*fx+ix],q=g[iy*fx+x1],r=g[y1*fx+ix],s=g[y1*fx+x1]; o[y*w+x]=(p+(q-p)*a)*(1-b)+(r+(s-r)*a)*b; } free(g); }
