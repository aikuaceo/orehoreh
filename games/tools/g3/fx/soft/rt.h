// GLSL 을 C++ 로 옮겨 CPU 로 돌리기 위한 작은 받침(clang 확장 벡터). 미분은 2x2 화소를 두 번 돌려 얻는다
#pragma once
#include <cstdint>
#include <cstring>
#include <cmath>
#include <map>
#include <string>
#include <vector>
typedef float vec2 __attribute__((ext_vector_type(2)));
typedef float vec3 __attribute__((ext_vector_type(3)));
typedef float vec4 __attribute__((ext_vector_type(4)));
typedef unsigned char uc4 __attribute__((ext_vector_type(4)));
#define SI static inline __attribute__((always_inline))
struct mat2{ vec2 c[2]; vec2 operator[](int i) const { return c[i]; } }; struct mat3{ vec3 c[3]; vec3 operator[](int i) const { return c[i]; } }; struct mat4{ vec4 c[4]; vec4 operator[](int i) const { return c[i]; } };
SI vec2 operator*(const mat2&m,vec2 v){ return m.c[0]*v.x+m.c[1]*v.y; } SI vec3 operator*(const mat3&m,vec3 v){ return m.c[0]*v.x+m.c[1]*v.y+m.c[2]*v.z; } SI vec4 operator*(const mat4&m,vec4 v){ return m.c[0]*v.x+m.c[1]*v.y+m.c[2]*v.z+m.c[3]*v.w; }
SI vec2 operator*(vec2 v,const mat2&m){ return vec2{v.x*m.c[0].x+v.y*m.c[0].y,v.x*m.c[1].x+v.y*m.c[1].y}; }
SI mat2 operator*(const mat2&a,const mat2&b){ return mat2{{a*b.c[0],a*b.c[1]}}; } SI mat3 operator*(const mat3&a,const mat3&b){ return mat3{{a*b.c[0],a*b.c[1],a*b.c[2]}}; } SI mat4 operator*(const mat4&a,const mat4&b){ return mat4{{a*b.c[0],a*b.c[1],a*b.c[2],a*b.c[3]}}; }
struct Level{ int w,h; const uint8_t*p; const float*f; };
struct Tex{ int w=1,h=1,rep=0; std::vector<Level> lv; std::vector<std::vector<uint8_t>> d8; std::vector<std::vector<float>> df;
  SI vec4 tx(const Level&L,int x,int y){ if(L.f){ const float*q=L.f+(size_t(y)*L.w+x)*4; return vec4{q[0],q[1],q[2],q[3]}; } uc4 c; memcpy(&c,L.p+(size_t(y)*L.w+x)*4,4); return __builtin_convertvector(c,vec4)*(1.f/255.f); }
  inline vec4 at(int l,vec2 uv) const { const Level&L=lv[l]; float x=uv.x*L.w-.5f,y=uv.y*L.h-.5f; if(!(x>-1e7f&&x<1e7f&&y>-1e7f&&y<1e7f)) return vec4{0,0,0,0}; float fx=floorf(x),fy=floorf(y); int x0=(int)fx,y0=(int)fy,x1=x0+1,y1=y0+1; fx=x-fx; fy=y-fy;
    if(rep){ x0%=L.w; if(x0<0)x0+=L.w; x1%=L.w; if(x1<0)x1+=L.w; y0%=L.h; if(y0<0)y0+=L.h; y1%=L.h; if(y1<0)y1+=L.h; } else { auto c=[](int v,int n){ return v<0?0:v>=n?n-1:v; }; x0=c(x0,L.w); x1=c(x1,L.w); y0=c(y0,L.h); y1=c(y1,L.h); }
    vec4 a=tx(L,x0,y0),b=tx(L,x1,y0),c=tx(L,x0,y1),d=tx(L,x1,y1); vec4 e=a+(b-a)*fx,g=c+(d-c)*fx; return e+(g-e)*fy; }
};
typedef const Tex* sampler2D;
struct ShaderBase {
  int pass=0,ln=0,n=0; bool dd=false; vec4 (*R)[384]=nullptr; vec4 gl_FragColor=vec4{0,0,0,0},gl_FragCoord=vec4{0,0,0,0},gl_Position=vec4{0,0,0,1}; bool gl_FrontFacing=true;
  // 만들기
  SI vec2 V2(float a){ return vec2{a,a}; } SI vec2 V2(float a,float b){ return vec2{a,b}; } SI vec2 V2(vec2 a){ return a; } SI vec2 V2(vec3 a){ return a.xy; } SI vec2 V2(vec4 a){ return a.xy; }
  SI vec3 V3(float a){ return vec3{a,a,a}; } SI vec3 V3(float a,float b,float c){ return vec3{a,b,c}; } SI vec3 V3(vec2 a,float b){ return vec3{a.x,a.y,b}; } SI vec3 V3(float a,vec2 b){ return vec3{a,b.x,b.y}; } SI vec3 V3(vec3 a){ return a; } SI vec3 V3(vec4 a){ return a.xyz; }
  SI vec4 V4(float a){ return vec4{a,a,a,a}; } SI vec4 V4(float a,float b,float c,float d){ return vec4{a,b,c,d}; } SI vec4 V4(vec2 a,float b,float c){ return vec4{a.x,a.y,b,c}; } SI vec4 V4(float a,vec2 b,float c){ return vec4{a,b.x,b.y,c}; } SI vec4 V4(float a,float b,vec2 c){ return vec4{a,b,c.x,c.y}; } SI vec4 V4(vec2 a,vec2 b){ return vec4{a.x,a.y,b.x,b.y}; } SI vec4 V4(vec3 a,float b){ return vec4{a.x,a.y,a.z,b}; } SI vec4 V4(float a,vec3 b){ return vec4{a,b.x,b.y,b.z}; } SI vec4 V4(vec4 a){ return a; }
  SI mat2 M2(float a,float b,float c,float d){ return mat2{{vec2{a,b},vec2{c,d}}}; } SI mat2 M2(vec2 a,vec2 b){ return mat2{{a,b}}; } SI mat3 M3(vec3 a,vec3 b,vec3 c){ return mat3{{a,b,c}}; } SI mat3 M3(const mat3&m){ return m; } SI mat4 M4(vec4 a,vec4 b,vec4 c,vec4 d){ return mat4{{a,b,c,d}}; } SI mat4 M4(const mat4&m){ return m; } SI mat3 M3(const mat4&m){ return mat3{{m.c[0].xyz,m.c[1].xyz,m.c[2].xyz}}; }
  // 낱낱 셈
#define EW(name,ex) SI float name(float a){ typedef float T; return ex; } SI vec2 name(vec2 a){ typedef vec2 T; return ex; } SI vec3 name(vec3 a){ typedef vec3 T; return ex; } SI vec4 name(vec4 a){ typedef vec4 T; return ex; }
  EW(floor,__builtin_elementwise_floor(a)) EW(ceil,__builtin_elementwise_ceil(a)) EW(abs,__builtin_elementwise_abs(a)) EW(sin,__builtin_elementwise_sin(a)) EW(cos,__builtin_elementwise_cos(a)) EW(exp,__builtin_elementwise_exp(a)) EW(log,__builtin_elementwise_log(a)) EW(log2,__builtin_elementwise_log2(a)) EW(fract,a-__builtin_elementwise_floor(a)) EW(sqrt,__builtin_elementwise_sqrt(a)) EW(exp2,__builtin_elementwise_exp(a*(T)0.69314718f)) EW(inversesqrt,((T)1.f)/__builtin_elementwise_sqrt(a)) EW(radians,a*(T)0.01745329f)
  SI float sign(float a){ return a>0?1.f:a<0?-1.f:0.f; } SI vec2 sign(vec2 a){ return vec2{sign(a.x),sign(a.y)}; } SI vec3 sign(vec3 a){ return vec3{sign(a.x),sign(a.y),sign(a.z)}; }
  SI float tan(float a){ return tanf(a); } SI float asin(float a){ return asinf(a); } SI float acos(float a){ return acosf(a); } SI float atan(float a){ return atanf(a); } SI float atan(float y,float x){ return atan2f(y,x); }
  SI float min(float a,float b){ return a<b?a:b; } SI float max(float a,float b){ return a>b?a:b; } SI float pow(float a,float b){ return a<=0.f?(b==0.f?1.f:0.f):powf(a,b); } SI float mod(float a,float b){ return a-b*floorf(a/b); } SI float step(float e,float x){ return x<e?0.f:1.f; } SI float clamp(float x,float a,float b){ return min(max(x,a),b); } SI float mix(float a,float b,float t){ return a+(b-a)*t; } SI float smoothstep(float a,float b,float x){ float d=b-a,t=d!=0.f?clamp((x-a)/d,0.f,1.f):(x>=a?1.f:0.f); return t*t*(3.f-2.f*t); }
#define VF(T,N) SI T min(T a,T b){ return __builtin_elementwise_min(a,b); } SI T max(T a,T b){ return __builtin_elementwise_max(a,b); } SI T min(T a,float b){ return __builtin_elementwise_min(a,(T)b); } SI T max(T a,float b){ return __builtin_elementwise_max(a,(T)b); } \
  SI T mod(T a,T b){ return a-b*floor(a/b); } SI T mod(T a,float b){ return a-b*floor(a/b); } SI T clamp(T x,float a,float b){ return min(max(x,a),b); } SI T clamp(T x,T a,T b){ return min(max(x,a),b); } SI T mix(T a,T b,float t){ return a+(b-a)*t; } SI T mix(T a,T b,T t){ return a+(b-a)*t; } \
  SI T pow(T a,T b){ T r; for(int i=0;i<N;i++) r[i]=pow(a[i],b[i]); return r; } SI T step(float e,T x){ T r; for(int i=0;i<N;i++) r[i]=step(e,x[i]); return r; } SI T step(T e,T x){ T r; for(int i=0;i<N;i++) r[i]=step(e[i],x[i]); return r; } SI T smoothstep(float a,float b,T x){ T r; for(int i=0;i<N;i++) r[i]=smoothstep(a,b,x[i]); return r; } SI T smoothstep(T a,T b,T x){ T r; for(int i=0;i<N;i++) r[i]=smoothstep(a[i],b[i],x[i]); return r; } \
  SI float dot(T a,T b){ T c=a*b; float s=0; for(int i=0;i<N;i++) s+=c[i]; return s; } SI float length(T a){ return sqrtf(dot(a,a)); } SI float distance(T a,T b){ return length(a-b); } SI T normalize(T a){ float l=length(a); return a/(l>1e-20f?l:1e-20f); } SI T reflect(T i,T n){ return i-n*(2.f*dot(n,i)); }
  VF(vec2,2) VF(vec3,3) VF(vec4,4) SI float length(float a){ return fabsf(a); } SI float dot(float a,float b){ return a*b; }
  SI vec3 cross(vec3 a,vec3 b){ return a.yzx*b.zxy-a.zxy*b.yzx; }
  // 미분과 그림 뽑기
  SI vec4 up(float a){ return vec4{a,0,0,0}; } SI vec4 up(vec2 a){ return vec4{a.x,a.y,0,0}; } SI vec4 up(vec3 a){ return vec4{a.x,a.y,a.z,0}; } SI void dn(vec4 a,float&o){ o=a.x; } SI void dn(vec4 a,vec2&o){ o=a.xy; } SI void dn(vec4 a,vec3&o){ o=a.xyz; }
  template<class T> inline T der(T x,int m,float g){ int i=n++; T o; if(i>=384||!R){ dn(vec4{g,g,g,g},o); return o; } if(!pass){ R[ln][i]=up(x); dn(vec4{g,g,g,g},o); return o; } vec4 a=R[ln|1][i]-R[ln&~1][i],b=R[ln&~2][i]-R[ln|2][i]; vec4 r=m==0?a:m==1?b:__builtin_elementwise_abs(a)+__builtin_elementwise_abs(b); dn(r,o); return o; }
  inline float fwidth(float x){ return der(x,2,.004f); } inline vec2 fwidth(vec2 x){ return der(x,2,.004f); } inline vec3 fwidth(vec3 x){ return der(x,2,.004f); }
  inline float dFdx(float x){ return der(x,0,.004f); } inline vec2 dFdx(vec2 x){ return der(x,0,.004f); } inline vec3 dFdx(vec3 x){ return der(x,0,.004f); } inline float dFdy(float x){ return der(x,1,.004f); } inline vec2 dFdy(vec2 x){ return der(x,1,.004f); } inline vec3 dFdy(vec3 x){ return der(x,1,.004f); }
  static inline vec4 lod(sampler2D t,vec2 uv,vec2 dx,vec2 dy){ if(!t) return vec4{0,0,0,1}; int m=(int)t->lv.size()-1; if(m<=0) return t->at(0,uv); vec2 s=vec2{(float)t->w,(float)t->h}; dx*=s; dy*=s; float q=max(dot(dx,dx),dot(dy,dy)); float l=q>1.f?.5f*log2f(q):0.f; if(!(l<m)) return t->at(m,uv); int a=(int)l; float k=l-a; if(k<.12f) return t->at(a,uv); if(k>.88f) return t->at(a+1,uv); vec4 A=t->at(a,uv),B=t->at(a+1,uv); return A+(B-A)*k; }
  inline vec4 texture2D(sampler2D t,vec2 uv){ int i=n++; if(!R) return t?t->at(0,uv):vec4{0,0,0,1}; if(i>=384) return t->at(0,uv); if(!pass){ R[ln][i]=up(uv); int m=(int)t->lv.size()-1; return t->at(m<1?m:1,uv); } vec4 a=R[ln|1][i]-R[ln&~1][i],b=R[ln&~2][i]-R[ln|2][i]; return lod(t,uv,a.xy,b.xy); }
  inline vec4 textureGrad(sampler2D t,vec2 uv,vec2 dx,vec2 dy){ return lod(t,uv,dx,dy); } inline vec4 texture2DLodEXT(sampler2D t,vec2 uv,float l){ return t->at(0,uv); } inline vec4 textureLod(sampler2D t,vec2 uv,float l){ return t->at(0,uv); }
  virtual ~ShaderBase(){} virtual void run()=0; virtual void setU(const std::string&,const float*,int){} virtual void setT(const std::string&,sampler2D){}
};
struct VSBase:ShaderBase{ virtual int nA()=0; virtual const char* aName(int)=0; virtual int aSize(int)=0; virtual void setA(int,const float*)=0; virtual int nV()=0; virtual void getV(float*)=0; };
struct FSBase:ShaderBase{ virtual void setV(const float*)=0; };
struct Prog{ VSBase*(*vs)(); FSBase*(*fs)(); };
std::map<std::string,Prog>& progs(); struct Reg{ Reg(const char*n,Prog p){ progs()[n]=p; } };
