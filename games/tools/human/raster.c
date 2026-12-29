// Small z-buffer rasteriser used for film strips (no GPU, no Blender, milliseconds per figure).
// gcc -O3 -march=native -shared -fPIC -o libraster.so raster.c -lm
#include <math.h>
#include <stdlib.h>
static inline float mn(float a,float b){return a<b?a:b;} static inline float mx(float a,float b){return a>b?a:b;}
// scr: nv*3 (x px, y px, depth: smaller = nearer) ; nrm: nv*3 view-independent world normals ; col: nv*3 linear 0..1
// L: key dir(3) key col(3) sky(3) ground(3) viewdir(3) rim(1) ; mode 0 = lit, 1 = flat colour (shadow blob, multiplies)
void tris(int W,int H,float*rgb,float*zb,int nt,const int*tr,const float*s,const float*n,const float*c,const float*L,int mode,int cull,const float*uv,const float*tex,int tw,int th){
  for(int t=0;t<nt;t++){ const int a=tr[3*t],b=tr[3*t+1],d=tr[3*t+2];
    float ax=s[3*a],ay=s[3*a+1],bx=s[3*b],by=s[3*b+1],cx=s[3*d],cy=s[3*d+1];
    float ar=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax); if(fabsf(ar)<1e-9f) continue; if(cull&&ar>0) continue; // y down on screen: front faces are negative
    int x0=(int)floorf(mx(0,mn(ax,mn(bx,cx)))),x1=(int)ceilf(mn(W-1,mx(ax,mx(bx,cx)))),y0=(int)floorf(mx(0,mn(ay,mn(by,cy)))),y1=(int)ceilf(mn(H-1,mx(ay,mx(by,cy))));
    float ia=1.f/ar; int flip=ar>0;
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f;
      float w0=((bx-px)*(cy-py)-(by-py)*(cx-px))*ia,w1=((cx-px)*(ay-py)-(cy-py)*(ax-px))*ia,w2=1-w0-w1; if(w0<0||w1<0||w2<0) continue;
      float z=w0*s[3*a+2]+w1*s[3*b+2]+w2*s[3*d+2]; int i=y*W+x; float*o=rgb+3*i;
      if(mode==1){ if(zb[i]<z) continue; zb[i]=z-1e-5f; o[0]*=c[3*a];o[1]*=c[3*a+1];o[2]*=c[3*a+2]; continue; }
      if(z>=zb[i]) continue; zb[i]=z;
      float nx=w0*n[3*a]+w1*n[3*b]+w2*n[3*d],ny=w0*n[3*a+1]+w1*n[3*b+1]+w2*n[3*d+1],nz=w0*n[3*a+2]+w1*n[3*b+2]+w2*n[3*d+2];
      float l=1.f/sqrtf(nx*nx+ny*ny+nz*nz+1e-12f); nx*=l;ny*=l;nz*=l; if(flip&&!cull){nx=-nx;ny=-ny;nz=-nz;}
      float k=nx*L[0]+ny*L[1]+nz*L[2]; k=k>0?k:0; float h=.5f+.5f*ny; float v=fabsf(nx*L[12]+ny*L[13]+nz*L[14]); float r=1-v; r=r*r*r*L[15];
      float alb[3]={w0*c[3*a]+w1*c[3*b]+w2*c[3*d],w0*c[3*a+1]+w1*c[3*b+1]+w2*c[3*d+1],w0*c[3*a+2]+w1*c[3*b+2]+w2*c[3*d+2]};
      if(tex){ float u=w0*uv[2*a]+w1*uv[2*b]+w2*uv[2*d],vv=w0*uv[2*a+1]+w1*uv[2*b+1]+w2*uv[2*d+1]; u-=floorf(u);vv-=floorf(vv); int tx=(int)(u*tw),ty=(int)((1-vv)*th); if(tx>=tw)tx=tw-1; if(ty>=th)ty=th-1; if(ty<0)ty=0; const float*T=tex+3*(ty*tw+tx); alb[0]*=T[0];alb[1]*=T[1];alb[2]*=T[2]; }
      for(int j=0;j<3;j++) o[j]=alb[j]*(k*L[3+j]+h*L[6+j]+(1-h)*L[9+j])+r;
    } } }
void line(int W,int H,float*rgb,float*zb,float x0,float y0,float z0,float x1,float y1,float z1,float r,float g,float b,float alpha,float wd,int test){
  float dx=x1-x0,dy=y1-y0,l=sqrtf(dx*dx+dy*dy); int n=(int)(l*1.5f)+1; int R=(int)ceilf(wd);
  for(int i=0;i<=n;i++){ float t=(float)i/n,x=x0+dx*t,y=y0+dy*t,z=z0+(z1-z0)*t;
    for(int v=-R;v<=R;v++) for(int u=-R;u<=R;u++){ int X=(int)floorf(x)+u,Y=(int)floorf(y)+v; if(X<0||Y<0||X>=W||Y>=H) continue; float d=hypotf(X+.5f-x,Y+.5f-y); if(d>wd*.5f+.5f) continue; int k=Y*W+X; if(test&&zb[k]<z) continue; float a=alpha*mn(1.f,wd*.5f+.5f-d); if(test) a*=.6f; float*o=rgb+3*k; o[0]+=(r-o[0])*a;o[1]+=(g-o[1])*a;o[2]+=(b-o[2])*a; } } }
