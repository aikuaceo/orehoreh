// 법선 그림 다듬기(빠른 셈). gcc -O3 -march=native -shared -fPIC -o libnrm.so normals_c.c -lm   (normals_enc.py 가 없으면 스스로 만든다)
#include <math.h>
#include <string.h>
#include <stdlib.h>
typedef unsigned char u8;
static const int DX[8]={1,0,-1,0,1,1,-1,-1},DY[8]={0,1,0,-1,1,-1,1,-1};
static inline void nz(float*v){float l=sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2]);if(l>1e-6f){v[0]/=l;v[1]/=l;v[2]/=l;}}
// 같은 묶음 안에서 고르게. g=0 은 건너뛴다
void smooth(float*n,const u8*g,int c,int h,int w,float k,int it){
  float*t=malloc(sizeof(float)*3*h*w);
  for(int q=0;q<c;q++,n+=3*h*w,g+=h*w)for(int i=0;i<it;i++){memcpy(t,n,sizeof(float)*3*h*w);
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){int o=y*w+x;if(!g[o])continue;float a[3]={t[o*3]*k,t[o*3+1]*k,t[o*3+2]*k};
      for(int j=0;j<8;j++){int X=x+DX[j],Y=y+DY[j];if(X<0||Y<0||X>=w||Y>=h)continue;int p=Y*w+X;if(g[p]!=g[o])continue;float f=j<4?1.f:.6f;a[0]+=t[p*3]*f;a[1]+=t[p*3+1]*f;a[2]+=t[p*3+2]*f;}
      nz(a);n[o*3]=a[0];n[o*3+1]=a[1];n[o*3+2]=a[2];}}
  free(t);}
// 테두리 도트(on 이고 g=0)는 몸에서 바깥쪽을 본다
void rim(float*n,const u8*g,const u8*on,int c,int h,int w,float z){float s=sqrtf(1-z*z);
  for(int q=0;q<c;q++,n+=3*h*w,g+=h*w,on+=h*w)for(int y=0;y<h;y++)for(int x=0;x<w;x++){int o=y*w+x;if(!on[o]||g[o])continue;float a=0,b=0;
    for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++){if(!dx&&!dy)continue;int X=x+dx,Y=y+dy;if(X<0||Y<0||X>=w||Y>=h||!g[Y*w+X])continue;float f=1.f/(dx*dx+dy*dy);a-=dx*f;b+=dy*f;}
    float l=sqrtf(a*a+b*b);if(l<1e-4f){n[o*3]=n[o*3+1]=0;n[o*3+2]=1;}else{n[o*3]=a/l*s;n[o*3+1]=b/l*s;n[o*3+2]=z;}}}
// 면으로 모으기: 이웃과 같은 번호면 lam 만큼 상을 준다. d 는 결과(번호), 없는 도트는 0
void facet(const float*n,const u8*m,const u8*on,u8*d,int c,int h,int w,const float*D,int nd,float lam,int it){
  u8*own=malloc(h*w);
  for(int q=0;q<c;q++,n+=3*h*w,m+=h*w,on+=h*w,d+=h*w){
    for(int o=0;o<h*w;o++){d[o]=255;if(!on[o])continue;float b=-9;for(int i=0;i<nd;i++){float s=n[o*3]*D[i*3]+n[o*3+1]*D[i*3+1]+n[o*3+2]*D[i*3+2];if(s>b){b=s;d[o]=i;}}own[o]=d[o];}
    for(int t=0;t<it*2;t++)for(int y=0;y<h;y++)for(int x=(y+t)&1;x<w;x+=2){int o=y*w+x;if(!on[o])continue;u8 nb[8];float f[8];int k=0;
      for(int j=0;j<8;j++){int X=x+DX[j],Y=y+DY[j];if(X<0||Y<0||X>=w||Y>=h)continue;int p=Y*w+X;if(!on[p]||m[p]!=m[o])continue;nb[k]=d[p];f[k++]=j<4?1.f:.5f;}
      float be=1e9;u8 bd=d[o];for(int j=-2;j<k;j++){u8 l=j==-2?own[o]:j==-1?d[o]:nb[j];float e=1-(n[o*3]*D[l*3]+n[o*3+1]*D[l*3+1]+n[o*3+2]*D[l*3+2]);for(int i=0;i<k;i++)if(nb[i]==l)e-=lam*f[i];if(e<be-1e-6f){be=e;bd=l;}}d[o]=bd;}
    for(int o=0;o<h*w;o++)if(!on[o])d[o]=0;}
  free(own);}
