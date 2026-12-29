// tiny g-buffer rasteriser: triangle id, perspective-correct barycentrics, depth. gcc -O3 -march=native -shared -fPIC
#include <math.h>
static inline float mn(float a,float b){return a<b?a:b;} static inline float mx(float a,float b){return a>b?a:b;}
void gbuf(int W,int H,int nt,const int*tr,const float*s,int cull,int base,float zadd,float*zb,int*id,float*bc){
  for(int t=0;t<nt;t++){ const int a=tr[3*t],b=tr[3*t+1],d=tr[3*t+2]; float ax=s[3*a],ay=s[3*a+1],az=s[3*a+2],bx=s[3*b],by=s[3*b+1],bz=s[3*b+2],cx=s[3*d],cy=s[3*d+1],cz=s[3*d+2];
    if(az<.02f||bz<.02f||cz<.02f) continue; float ar=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax); if(fabsf(ar)<1e-9f) continue; if(cull==1&&ar>0) continue; if(cull==2&&ar<0) continue; // y down: front faces are negative
    int x0=(int)floorf(mx(0,mn(ax,mn(bx,cx)))),x1=(int)ceilf(mn(W-1,mx(ax,mx(bx,cx)))),y0=(int)floorf(mx(0,mn(ay,mn(by,cy)))),y1=(int)ceilf(mn(H-1,mx(ay,mx(by,cy)))); float ia=1.f/ar;
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f; float w0=((bx-px)*(cy-py)-(by-py)*(cx-px))*ia,w1=((cx-px)*(ay-py)-(cy-py)*(ax-px))*ia,w2=1-w0-w1; if(w0<0||w1<0||w2<0) continue;
      float i0=w0/az,i1=w1/bz,i2=w2/cz,k=1.f/(i0+i1+i2),z=k+zadd; int i=y*W+x; if(z>=zb[i]) continue; zb[i]=z; id[i]=base+t; bc[2*i]=i0*k; bc[2*i+1]=i1*k; } } }
// uv-space fill: writes triangle id and barycentrics for every texel centre inside (with a small grow)
void uvid(int S,int nt,const float*uv,float grow,int*id,float*bc){
  for(int pass=0;pass<2;pass++) for(int t=0;t<nt;t++){ const float*q=uv+6*t; float ax=q[0]*S,ay=(1-q[1])*S,bx=q[2]*S,by=(1-q[3])*S,cx=q[4]*S,cy=(1-q[5])*S; float ar=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax); if(fabsf(ar)<1e-7f) continue; float ia=1.f/ar; float g=pass?grow:0.f;
    int x0=(int)floorf(mx(0,mn(ax,mn(bx,cx))-g)),x1=(int)ceilf(mn(S-1,mx(ax,mx(bx,cx))+g)),y0=(int)floorf(mx(0,mn(ay,mn(by,cy))-g)),y1=(int)ceilf(mn(S-1,mx(ay,mx(by,cy))+g));
    float la=hypotf(cx-bx,cy-by),lb=hypotf(ax-cx,ay-cy),lc=hypotf(bx-ax,by-ay),A=fabsf(ar); float ea=g*la/A,eb=g*lb/A,ec=g*lc/A;
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ int i=y*S+x; if(id[i]>=0) continue; float px=x+.5f,py=y+.5f; float w0=((bx-px)*(cy-py)-(by-py)*(cx-px))*ia,w1=((cx-px)*(ay-py)-(cy-py)*(ax-px))*ia,w2=1-w0-w1; if(w0<-ea-1e-4f||w1<-eb-1e-4f||w2<-ec-1e-4f) continue;
      if(pass){ w0=mx(0,w0);w1=mx(0,w1);w2=mx(0,w2); float s=1.f/(w0+w1+w2); w0*=s;w1*=s; } id[i]=t; bc[2*i]=w0; bc[2*i+1]=w1; } } }
// spread colours outward from covered texels (id>=0 or done) : k channels
void spread(int S,int k,float*im,unsigned char*c,int it){ static const int D[8][2]={{1,0},{-1,0},{0,1},{0,-1},{1,1},{-1,1},{1,-1},{-1,-1}};
  for(int n=0;n<it;n++){ unsigned char mark=(unsigned char)(2+(n&1)); for(int y=0;y<S;y++) for(int x=0;x<S;x++){ int i=y*S+x; if(c[i]) continue; float w=0,a[8]={0}; for(int d=0;d<8;d++){ int X=x+D[d][0],Y=y+D[d][1]; if(X<0||Y<0||X>=S||Y>=S) continue; int j=Y*S+X; if(!c[j]||c[j]==200+(n&31)) continue; w+=1; for(int q=0;q<k;q++) a[q]+=im[j*k+q]; } if(w>0){ for(int q=0;q<k;q++) im[i*k+q]=a[q]/w; c[i]=(unsigned char)(200+(n&31)); } } (void)mark; } }
// distance from points to a polyline (3D): d, arc parameter 0..1, side sign by the reference normal
void polyd(int np,const float*p,const float*nr,int ns,const float*q,const float*cum,float maxd,float*d,float*t,float*sd){
  for(int i=0;i<np;i++){ float best=maxd*maxd,bt=-1,bs=0; const float*P=p+3*i,*N=nr+3*i; for(int k=0;k<ns-1;k++){ const float*a=q+3*k,*b=a+3; float ex=b[0]-a[0],ey=b[1]-a[1],ez=b[2]-a[2],vx=P[0]-a[0],vy=P[1]-a[1],vz=P[2]-a[2]; float l2=ex*ex+ey*ey+ez*ez+1e-12f,u=(vx*ex+vy*ey+vz*ez)/l2; u=u<0?0:u>1?1:u; float dx=vx-u*ex,dy=vy-u*ey,dz=vz-u*ez,D=dx*dx+dy*dy+dz*dz; if(D<best){ best=D; bt=cum[k]+u*(cum[k+1]-cum[k]); bs=(ey*dz-ez*dy)*N[0]+(ez*dx-ex*dz)*N[1]+(ex*dy-ey*dx)*N[2]; } }
    d[i]=bt<0?1e9f:sqrtf(best); t[i]=bt; sd[i]=bs>=0?1.f:-1.f; } }
