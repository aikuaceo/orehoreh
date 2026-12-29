// 병사 도트 변환기의 계산 부분. 삼각형 그리기(깊이 버퍼) → 픽셀마다 재료 다수결 → 명암 단계 → 외곽선.
// 빌드: gcc -O3 -march=native -shared -fPIC px.c -o libpx.so -lm
#include <stdint.h>
#include <math.h>
#include <string.h>
#include <stdlib.h>
#define MIN(a,b) ((a)<(b)?(a):(b))
#define MAX(a,b) ((a)>(b)?(a):(b))

// 꼭짓점 V(x,y,z) 는 표본 좌표(오른쪽, 아래, 보는 사람 쪽), A 는 보간할 6개 값(법선3, 빛 좌표3)
void raster(int W,int H,const float*V,const float*A,int nt,const int32_t*F,const uint16_t*sid,float*Z,float*AB,uint16_t*I){
  for(int t=0;t<nt;t++){
    const int a=F[t*3],b=F[t*3+1],c=F[t*3+2];
    float x0=V[a*3],y0=V[a*3+1],z0=V[a*3+2],x1=V[b*3],y1=V[b*3+1],z1=V[b*3+2],x2=V[c*3],y2=V[c*3+1],z2=V[c*3+2];
    float ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(fabsf(ar)<1e-9f) continue; float ia=1.f/ar;
    int X0=(int)floorf(MIN(x0,MIN(x1,x2))),X1=(int)ceilf(MAX(x0,MAX(x1,x2))),Y0=(int)floorf(MIN(y0,MIN(y1,y2))),Y1=(int)ceilf(MAX(y0,MAX(y1,y2)));
    X0=MAX(X0,0);Y0=MAX(Y0,0);X1=MIN(X1,W-1);Y1=MIN(Y1,H-1);
    for(int y=Y0;y<=Y1;y++){ float py=y+.5f; for(int x=X0;x<=X1;x++){ float px=x+.5f;
      float w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))*ia, w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))*ia, w2=1.f-w0-w1;
      if(w0<-1e-5f||w1<-1e-5f||w2<-1e-5f) continue;
      float z=w0*z0+w1*z1+w2*z2; int k=y*W+x; if(z<=Z[k]) continue;
      Z[k]=z; I[k]=sid[t]; if(AB){ float*o=AB+k*6; const float*p=A+a*6,*q=A+b*6,*r=A+c*6; for(int j=0;j<6;j++) o[j]=w0*p[j]+w1*q[j]+w2*r[j]; }
    }}
  }
}
// 표본 S*S 개를 한 픽셀로. 표면마다 무게(wgt)를 곱해 다수결. 결과: 이긴 표면, 평균 법선, 깊이, 그늘 비율, 채움 비율
void reduce(int S,int w,int h,const uint16_t*I,const float*Z,const float*AB,const float*LZ,int LW,int LH,float bias,
            const float*wgt,const float*covmin,int ns,uint16_t*oi,float*on,float*oz,float*osh,float*ocov){
  int W=w*S; float*cnt=(float*)calloc(ns,4),*sn=(float*)calloc(ns*3,4),*sz=(float*)calloc(ns,4),*ss=(float*)calloc(ns,4); int lst[256];
  for(int py=0;py<h;py++)for(int px=0;px<w;px++){ int nl=0,tot=0;
    for(int j=0;j<S;j++)for(int i=0;i<S;i++){ int k=(py*S+j)*W+px*S+i; int id=I[k]; if(!id) continue; tot++;
      if(cnt[id]==0){ if(nl<256) lst[nl++]=id; else continue; }
      const float*a=AB+k*6; float nx=a[0],ny=a[1],nz=a[2]; if(nz<0){nx=-nx;ny=-ny;nz=-nz;} float l=1.f/sqrtf(nx*nx+ny*ny+nz*nz+1e-12f);
      cnt[id]+=1; sn[id*3]+=nx*l; sn[id*3+1]+=ny*l; sn[id*3+2]+=nz*l; sz[id]+=Z[k];
      if(LZ){ int lx=(int)a[3],ly=(int)a[4]; if(lx>=0&&ly>=0&&lx<LW&&ly<LH && LZ[ly*LW+lx]>a[5]+bias) ss[id]+=1; } }
    int o=py*w+px; oi[o]=0; ocov[o]=(float)tot/(S*S); float best=0; int bi=0;
    for(int q=0;q<nl;q++){ int id=lst[q]; float f=cnt[id]*wgt[id]; if(f>best){best=f;bi=id;} }
    // 얇은 표면(covmin 이 낮은 것)은 적은 비율로도 픽셀을 차지한다
    if(bi){ int ok= tot>=0.5f*S*S; for(int q=0;q<nl&&!ok;q++){ int id=lst[q]; if(cnt[id]>=covmin[id]*S*S){ ok=1; bi=id; } }
      if(ok){ float c=cnt[bi]; oi[o]=bi; on[o*3]=sn[bi*3]/c; on[o*3+1]=sn[bi*3+1]/c; on[o*3+2]=sn[bi*3+2]/c; oz[o]=sz[bi]/c; osh[o]=ss[bi]/c; } }
    for(int q=0;q<nl;q++){ int id=lst[q]; cnt[id]=0; sn[id*3]=sn[id*3+1]=sn[id*3+2]=0; sz[id]=0; ss[id]=0; }
  }
  free(cnt);free(sn);free(sz);free(ss);
}
