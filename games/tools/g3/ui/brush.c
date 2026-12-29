// 붓털 흉내 엔진. 붓을 수백 가닥의 털로 보고, 털마다 먹의 양과 종이 결을 따져 먹을 묻힌다.
//   gcc -O3 -march=native -ffast-math -shared -fPIC -o brush.so brush.c -lm
// 배열은 모두 float, 크기 w*h. D=먹의 짙기, T=먹이 닿은 때(0..1, 없으면 -1), H=종이 결 높이(0..1)
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static inline uint32_t rnd32(uint32_t *s){ uint32_t x=*s; x^=x<<13; x^=x>>17; x^=x<<5; return *s=x; }
static inline float rnd(uint32_t *s){ return (rnd32(s)&0xffffff)/16777216.0f; }
static inline float clampf(float v,float a,float b){ return v<a?a:v>b?b:v; }
static inline float smooth(float a,float b,float x){ float t=clampf((x-a)/(b-a),0,1); return t*t*(3-2*t); }
static float hash2(int x,int y,uint32_t s){ uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u+s*2246822519u; h=(h^(h>>13))*1274126177u; return ((h^(h>>16))&0xffffff)/16777216.0f; }
static float vnoise(float x,float y,uint32_t s){ int xi=(int)floorf(x), yi=(int)floorf(y); float fx=x-xi, fy=y-yi; fx=fx*fx*(3-2*fx); fy=fy*fy*(3-2*fy);
  float a=hash2(xi,yi,s),b=hash2(xi+1,yi,s),c=hash2(xi,yi+1,s),d=hash2(xi+1,yi+1,s); return a+(b-a)*fx+(c-a)*fy+(a-b-c+d)*fx*fy; }

// 짧은 토막 하나를 부드러운 막대 모양으로 찍는다. 같은 획 안에서는 가장 짙은 값을 쓴다.
static inline void capsule(float*S,float*Ts,const float*H,int w,int h,float x0,float y0,float x1,float y1,float r,float load,float grain,float soft,float amt,float t){
  float pad=r+1.0f; int ax=(int)floorf(fminf(x0,x1)-pad), bx=(int)ceilf(fmaxf(x0,x1)+pad), ay=(int)floorf(fminf(y0,y1)-pad), by=(int)ceilf(fmaxf(y0,y1)+pad);
  if(ax<0)ax=0; if(ay<0)ay=0; if(bx>w-1)bx=w-1; if(by>h-1)by=h-1; float dx=x1-x0, dy=y1-y0, L=dx*dx+dy*dy; float iL=L>1e-6f?1.0f/L:0;
  for(int y=ay;y<=by;y++) for(int x=ax;x<=bx;x++){ float px=x-x0, py=y-y0; float k=clampf((px*dx+py*dy)*iL,0,1); float ex=px-k*dx, ey=py-k*dy; float d=sqrtf(ex*ex+ey*ey); if(d>=pad) continue;
    float cov=clampf(r+0.5f-d+0.35f,0,1); if(cov<=0) continue; int i=y*w+x; float c=smooth(-soft,soft,load-H[i]*grain); float a=cov*c*amt; if(a<=0.004f) continue; if(a>S[i]){ if(Ts&&S[i]<0.05f) Ts[i]=t; S[i]=a; } } }

typedef struct {
  float R;        // 가장 눌렀을 때 붓 반지름(px)
  int   nb;       // 털 가닥 수
  float ink;      // 처음 먹의 양 (0.3 마른 붓 ~ 1.6 흠뻑)
  float dry;      // 길이에 따라 먹이 마르는 빠르기
  float grain;    // 종이 결의 세기 (0 매끈 ~ 1 거침)
  float amt;      // 한 가닥이 남기는 짙기
  float hair;     // 털 굵기 (R 에 대한 비율)
  float asp;      // 붓 자국의 앞뒤 길이 비율
  float split;    // 털이 갈라지는 정도 (0~1)
  float jit;      // 떨림
  float t0,t1;    // 시간 (글씨 쓰는 연출용)
  uint32_t seed;
  float lag;      // 붓끝이 따라오는 정도 0..1
  float add;      // 겹칠 때 더해지는 정도
  float streak;   // 붓결(비백)의 세기: 털 사이가 비어 생기는 긴 흰 줄
  float side;     // 옆으로 눕힌 붓(측봉): 한쪽은 짙고 한쪽은 마른다 (-1..1)
  float nibA;     // 붓을 눕힌 각도(라디안)
  float nib;      // 0 이면 둥근 붓, 1 이면 눕힌 각도대로 납작한 자국
} Brush;

// X,Y,P : 촘촘히 나눈 붓길(약 1px 간격). P = 누름 0..1
void stroke(float*D,float*T,const float*H,int w,int h,const float*X,const float*Y,const float*P,int n,const Brush*b){
  if(n<2) return; uint32_t s=b->seed*2654435761u+12345u; if(!s) s=1; for(int i=0;i<6;i++) rnd32(&s);
  float minx=1e9,miny=1e9,maxx=-1e9,maxy=-1e9; for(int i=0;i<n;i++){ float r=b->R*P[i]*1.6f+4; if(X[i]-r<minx)minx=X[i]-r; if(X[i]+r>maxx)maxx=X[i]+r; if(Y[i]-r<miny)miny=Y[i]-r; if(Y[i]+r>maxy)maxy=Y[i]+r; }
  int ox=(int)floorf(minx), oy=(int)floorf(miny); if(ox<0)ox=0; if(oy<0)oy=0; int ex=(int)ceilf(maxx), ey=(int)ceilf(maxy); if(ex>w-1)ex=w-1; if(ey>h-1)ey=h-1; int bw=ex-ox+1, bh=ey-oy+1; if(bw<2||bh<2) return;
  float*S=calloc((size_t)bw*bh,4), *Ts=T?malloc((size_t)bw*bh*4):NULL, *Hl=malloc((size_t)bw*bh*4); for(int y=0;y<bh;y++) memcpy(Hl+(size_t)y*bw,H+(size_t)(y+oy)*w+ox,(size_t)bw*4); if(Ts) for(size_t i=0;i<(size_t)bw*bh;i++) Ts[i]=-1;
  int nb=b->nb; float *u=malloc(nb*4),*v=malloc(nb*4),*q=malloc(nb*4),*hx=malloc(nb*4),*hy=malloc(nb*4),*ph=malloc(nb*4),*th=malloc(nb*4);
  for(int i=0;i<nb;i++){ float a=rnd(&s)*6.2831853f, r=sqrtf(rnd(&s)); u[i]=cosf(a)*r; v[i]=sinf(a)*r; float cl=vnoise(u[i]*3.1f+9.7f,v[i]*2.2f+3.3f,b->seed+7), c2=vnoise(u[i]*9.0f+1.7f,v[i]*5.0f+8.1f,b->seed+11);
    float st=vnoise(u[i]*7.0f+40.3f,b->seed%89,b->seed+21)*0.6f+vnoise(u[i]*19.0f+11.9f,b->seed%83,b->seed+22)*0.4f;
    q[i]=b->ink*(0.80f+0.22f*cl+0.16f*c2-0.12f*r)+b->streak*(st-0.5f)*1.1f+b->side*u[i]*0.55f; ph[i]=rnd(&s)*1000; th[i]=0.7f+0.6f*rnd(&s); }
  // 처음 붓 방향
  int k=n>12?12:n-1; float hdx=X[k]-X[0], hdy=Y[k]-Y[0], hl=sqrtf(hdx*hdx+hdy*hdy)+1e-6f; hdx/=hl; hdy/=hl; float trav=0; float len=0; for(int i=1;i<n;i++) len+=hypotf(X[i]-X[i-1],Y[i]-Y[i-1]);
  float rot=b->lag; float acc=0; 
  for(int j=0;j<n;j++){
    if(j){ float dx=X[j]-X[j-1], dy=Y[j]-Y[j-1], d=sqrtf(dx*dx+dy*dy); trav+=d; if(d>1e-5f){ float m=rot*d/(b->R*0.9f+1); if(m>1)m=1; hdx+=(dx/d-hdx)*m; hdy+=(dy/d-hdy)*m; float l=sqrtf(hdx*hdx+hdy*hdy); if(l>1e-4f){ hdx/=l; hdy/=l; } } }
    float p=P[j], r=b->R*p; float ncx=cosf(b->nibA), ncy=sinf(b->nibA); float t=b->t0+(b->t1-b->t0)*(len>0?trav/len:0); float nx=-hdy, ny=hdx; float hair=b->R*b->hair*(0.35f+0.65f*p); if(hair<0.42f) hair=0.42f;
    for(int i=0;i<nb;i++){
      // 붓이 마를수록 털이 뭉쳐 갈라진다
      float sp=1+b->split*0.35f*(vnoise(u[i]*4+b->seed,trav*0.012f/(b->R/20.0f+0.2f),b->seed+3)-0.5f)*2*(0.3f+trav/(b->R*14+1)); float jx=b->jit*(vnoise(ph[i],trav*0.08f,b->seed+5)-0.5f)*r*0.25f;
      float cu=u[i]*r*sp+jx, cv=v[i]*r*b->asp; float x=nx*cu+hdx*cv, y=ny*cu+hdy*cv; if(b->nib>0){ float al=x*ncx+y*ncy, ac=-x*ncy+y*ncx; ac*=1-b->nib*0.72f; x=al*ncx-ac*ncy; y=al*ncy+ac*ncx; } x+=X[j]-ox; y+=Y[j]-oy;
      if(j){ float left=q[i]-b->dry*trav/(b->R*10+1)*(0.75f+0.5f*vnoise(ph[i]*0.37f,trav*0.02f,b->seed+9)); float press=0.6f+0.5f*sqrtf(p); float sn=vnoise(u[i]*16.0f+60.0f,trav*0.35f/(b->R+4),b->seed+31)-0.5f; float ld=left*press+b->streak*sn*(0.25f+0.75f*clampf(trav/(b->R*5+1),0,1)); 
        if(ld>-0.12f) capsule(S,Ts,Hl,bw,bh,hx[i],hy[i],x,y,hair*th[i],ld,b->grain,0.13f,b->amt*(0.82f+0.18f*clampf(left,0,1)),t); }
      hx[i]=x; hy[i]=y; }
    (void)acc; }
  for(int y=0;y<bh;y++) for(int x=0;x<bw;x++){ size_t i=(size_t)y*bw+x; float a=S[i]; if(a<=0) continue; size_t o=(size_t)(y+oy)*w+x+ox; float d0=D[o]; float mx=a>d0?a:d0; D[o]=mx+(a<d0?a:d0)*b->add; if(T&&Ts[i]>=0&&(T[o]<0||d0<0.12f)) T[o]=Ts[i]; }
  free(S); free(Ts); free(Hl); free(u); free(v); free(q); free(hx); free(hy); free(ph); free(th); }

// 먹 방울. 모양이 고르지 않은 동그라미.
void blot(float*D,float*T,const float*H,int w,int h,float cx,float cy,float r,float ang,float elong,float dens,float rough,float t,uint32_t seed){
  float R=r*(1+elong)*1.5f+2; int ax=(int)floorf(cx-R), bx=(int)ceilf(cx+R), ay=(int)floorf(cy-R), by=(int)ceilf(cy+R); if(ax<0)ax=0; if(ay<0)ay=0; if(bx>w-1)bx=w-1; if(by>h-1)by=h-1; float ca=cosf(ang), sa=sinf(ang);
  for(int y=ay;y<=by;y++) for(int x=ax;x<=bx;x++){ float dx=x-cx, dy=y-cy; float a=(dx*ca+dy*sa)/(1+elong), b=-dx*sa+dy*ca; float d=sqrtf(a*a+b*b); float an=atan2f(b,a); float rr=r*(1+rough*(vnoise(an*1.6f+20,seed%97,seed)-0.5f)*1.2f+rough*0.5f*(vnoise(an*4.7f+50,3,seed+1)-0.5f)); float c=clampf(rr-d+0.5f,0,1); if(c<=0) continue; int i=y*w+x; float edge=0.82f+0.18f*smooth(rr*0.55f,rr,d); float v=dens*c*edge*(0.9f+0.1f*(1-H[i])); if(v>D[i]){ if(T&&D[i]<0.12f) T[i]=t; D[i]=v; } else D[i]+=v*0.15f; } }

// 번짐: 종이 결에 따라 다르게 퍼진다. C = 퍼지는 정도(0..1) 지도
void diffuse(float*D,const float*C,int w,int h,int iters,float k){
  float*N=malloc((size_t)w*h*4); for(int it=0;it<iters;it++){ 
    for(int y=0;y<h;y++){ int yu=y?y-1:y, yd=y<h-1?y+1:y; for(int x=0;x<w;x++){ int xl=x?x-1:x, xr=x<w-1?x+1:x; size_t i=(size_t)y*w+x; float c=C[i], d=D[i]; size_t a=(size_t)y*w+xl,b=(size_t)y*w+xr,e=(size_t)yu*w+x,f=(size_t)yd*w+x; N[i]=d+k*(fminf(c,C[a])*(D[a]-d)+fminf(c,C[b])*(D[b]-d)+fminf(c,C[e])*(D[e]-d)+fminf(c,C[f])*(D[f]-d)); } }
    memcpy(D,N,(size_t)w*h*4); } free(N); }

// 결 잡음(여러 겹). out 에 0..1
void fbm(float*out,int w,int h,float fx,float fy,int oct,float gain,float ox,float oy,uint32_t seed){
  for(int y=0;y<h;y++) for(int x=0;x<w;x++){ float a=1,sum=0,n=0,X=(x+ox)*fx,Y=(y+oy)*fy; for(int o=0;o<oct;o++){ sum+=a*vnoise(X,Y,seed+o*17); n+=a; a*=gain; X=X*2.03f+17.1f; Y=Y*2.03f+9.7f; } out[(size_t)y*w+x]=sum/n; } }
