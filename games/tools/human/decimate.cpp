// Half-edge-collapse mesh simplifier. The result only uses vertices of the input, so one result fits every body shape (same topology everywhere).
// Cost = quadric error summed over K shapes/poses, so loops needed for bending survive. UV seams and open borders are kept as lines.
// g++ -O3 -march=native -shared -fPIC -o libdecimate.so decimate.cpp
#include <vector>
#include <queue>
#include <cmath>
#include <algorithm>
#include <map>
#include <set>
#include <cstring>
using namespace std; typedef double D;
struct Q{ D a[10]; Q(){memset(a,0,sizeof a);} void add(const D*n,D d,D w){ a[0]+=w*n[0]*n[0];a[1]+=w*n[0]*n[1];a[2]+=w*n[0]*n[2];a[3]+=w*n[0]*d;a[4]+=w*n[1]*n[1];a[5]+=w*n[1]*n[2];a[6]+=w*n[1]*d;a[7]+=w*n[2]*n[2];a[8]+=w*n[2]*d;a[9]+=w*d*d; }
  void operator+=(const Q&o){for(int i=0;i<10;i++)a[i]+=o.a[i];} D ev(const D*p)const{ D x=p[0],y=p[1],z=p[2]; return a[0]*x*x+2*a[1]*x*y+2*a[2]*x*z+2*a[3]*x+a[4]*y*y+2*a[5]*y*z+2*a[6]*y+a[7]*z*z+2*a[8]*z+a[9]; } };
static inline void sub(const D*a,const D*b,D*o){o[0]=a[0]-b[0];o[1]=a[1]-b[1];o[2]=a[2]-b[2];}
static inline void crs(const D*a,const D*b,D*o){o[0]=a[1]*b[2]-a[2]*b[1];o[1]=a[2]*b[0]-a[0]*b[2];o[2]=a[0]*b[1]-a[1]*b[0];}
static inline D dot(const D*a,const D*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
extern "C" int simplify(int nw,const int*pg,int np,int K,const D*pos,int nt,int*tri,const D*rw,const unsigned char*lock,D wb,D ws,int target,D maxerr,D shape,D*lasterr){
  vector<vector<int>> vt(np); vector<char> alive(nt,1); auto P=[&](int k,int p){return pos+3*((size_t)k*np+p);} ;
  for(int t=0;t<nt;t++) for(int j=0;j<3;j++) vt[pg[tri[3*t+j]]].push_back(t);
  vector<Q> q((size_t)np*K);
  // edges: count and seam test
  map<pair<int,int>,vector<pair<int,int>>> E; // (p,p) -> (tri,corner)
  for(int t=0;t<nt;t++) for(int j=0;j<3;j++){ int a=pg[tri[3*t+j]],b=pg[tri[3*t+(j+1)%3]]; E[{min(a,b),max(a,b)}].push_back({t,j}); }
  vector<char> bord(np,0),seam(np,0); set<pair<int,int>> be,se;
  for(int k=0;k<K;k++) for(int t=0;t<nt;t++){ int a=pg[tri[3*t]],b=pg[tri[3*t+1]],c=pg[tri[3*t+2]]; D u[3],v[3],n[3]; sub(P(k,b),P(k,a),u);sub(P(k,c),P(k,a),v);crs(u,v,n); D l=sqrt(dot(n,n)); if(l<1e-14) continue; for(int i=0;i<3;i++)n[i]/=l; D d=-dot(n,P(k,a)); D w=l*.5*(rw[a]+rw[b]+rw[c])/3; q[(size_t)a*K+k].add(n,d,w);q[(size_t)b*K+k].add(n,d,w);q[(size_t)c*K+k].add(n,d,w); }
  for(auto&e:E){ int a=e.first.first,b=e.first.second; bool B=e.second.size()==1,S=false; if(e.second.size()==2){ auto x=e.second[0],y=e.second[1]; int x0=tri[3*x.first+x.second],x1=tri[3*x.first+(x.second+1)%3],y0=tri[3*y.first+y.second],y1=tri[3*y.first+(y.second+1)%3]; if(pg[x0]!=pg[y0]) swap(y0,y1); S=(x0!=y0||x1!=y1); }
    if(!B&&!S) continue; if(B){bord[a]=bord[b]=1;be.insert(e.first);} else {seam[a]=seam[b]=1;se.insert(e.first);} D w0=B?wb:ws;
    for(int k=0;k<K;k++) for(auto&x:e.second){ int t=x.first; int A=pg[tri[3*t]],Bp=pg[tri[3*t+1]],C=pg[tri[3*t+2]]; D u[3],v[3],n[3],ed[3],m[3]; sub(P(k,Bp),P(k,A),u);sub(P(k,C),P(k,A),v);crs(u,v,n);sub(P(k,b),P(k,a),ed);crs(n,ed,m); D l=sqrt(dot(m,m)); if(l<1e-14)continue; for(int i=0;i<3;i++)m[i]/=l; D d=-dot(m,P(k,a)),w=dot(ed,ed)*w0*(rw[a]+rw[b])*.5; q[(size_t)a*K+k].add(m,d,w);q[(size_t)b*K+k].add(m,d,w); } }
  vector<int> ver(np,0); struct It{D c;int u,v,su,sv;bool operator<(const It&o)const{return c>o.c;}}; priority_queue<It> pq;
  auto nb=[&](int p,vector<int>&o){o.clear();for(int t:vt[p])if(alive[t])for(int j=0;j<3;j++){int r=pg[tri[3*t+j]];if(r!=p)o.push_back(r);}sort(o.begin(),o.end());o.erase(unique(o.begin(),o.end()),o.end());};
  auto shared=[&](int u,int v,vector<int>&o){o.clear();for(int t:vt[u])if(alive[t]){for(int j=0;j<3;j++)if(pg[tri[3*t+j]]==v){o.push_back(t);break;}}};
  vector<int> n1,n2,cm,sh;
  auto isB=[&](int a,int b){ shared(a,b,sh); return sh.size()==1; };
  auto isS=[&](int a,int b){ shared(a,b,sh); if(sh.size()!=2) return false; int w[2][2]; for(int i=0;i<2;i++) for(int j=0;j<3;j++){ int x=tri[3*sh[i]+j]; if(pg[x]==a)w[i][0]=x; if(pg[x]==b)w[i][1]=x; } return w[0][0]!=w[1][0]||w[0][1]!=w[1][1]; };
  auto cost=[&](int u,int v)->D{ // u -> v ; <0 = not allowed
    if(lock[u]) return -1; bool eb=isB(u,v); bool es=!eb&&isS(u,v);
    if(bord[u]&&!eb) return -1; if(seam[u]&&!es&&!(eb&&!seam[u])){ if(!(eb&&bord[u])) return -1; }
    // wedges of u must all be mapped
    vector<int> wu; for(int t:vt[u])if(alive[t])for(int j=0;j<3;j++)if(pg[tri[3*t+j]]==u)wu.push_back(tri[3*t+j]); sort(wu.begin(),wu.end());wu.erase(unique(wu.begin(),wu.end()),wu.end());
    shared(u,v,sh); if(sh.empty()) return -1; for(int w:wu){ bool ok=false; for(int t:sh) for(int j=0;j<3;j++) if(tri[3*t+j]==w) ok=true; if(!ok) return -1; }
    nb(u,n1);nb(v,n2);cm.clear();set_intersection(n1.begin(),n1.end(),n2.begin(),n2.end(),back_inserter(cm)); if((int)cm.size()!=(int)sh.size()) return -1;
    if(n1.size()<=3&&!bord[u]) {}
    D c=0,wq=0; for(int k=0;k<K;k++){ Q s=q[(size_t)u*K+k]; s+=q[(size_t)v*K+k]; c+=max(0.,s.ev(P(k,v)));
      for(int t:vt[u]) if(alive[t]){ int id[3]; bool hasv=false; for(int j=0;j<3;j++){id[j]=pg[tri[3*t+j]]; if(id[j]==v)hasv=true;} if(hasv) continue; D a[3],b[3],n0[3],n3[3]; sub(P(k,id[1]),P(k,id[0]),a);sub(P(k,id[2]),P(k,id[0]),b);crs(a,b,n0); int jd[3]; for(int j=0;j<3;j++) jd[j]=id[j]==u?v:id[j]; const D*A=P(k,jd[0]),*B=P(k,jd[1]),*C=P(k,jd[2]); sub(B,A,a);sub(C,A,b);crs(a,b,n3); D l0=sqrt(dot(n0,n0)),l1=sqrt(dot(n3,n3)); if(l1<1e-12) return -1; if(l0>1e-12&&dot(n0,n3)/(l0*l1)<(k==0?.35:.05)) return -1; D e[3]; sub(C,B,e); D sm=dot(a,a)+dot(b,b)+dot(e,e); D ql=l1*3.4641/sm; if(k==0&&ql<.12) return -1; if(k==0) wq=max(wq,1-ql); } }
    D len=0; {D e[3];sub(P(0,u),P(0,v),e);len=dot(e,e);} return (c/K+1e-7*len*rw[u])*(1+shape*wq*wq*wq); };
  auto push=[&](int u,int v){ D c=cost(u,v); if(c>=0) pq.push({c,u,v,ver[u],ver[v]}); };
  for(auto&e:E){push(e.first.first,e.first.second);push(e.first.second,e.first.first);} int n=nt; D le=0; vector<int> ring;
  while(n>target&&!pq.empty()){ It it=pq.top();pq.pop(); int u=it.u,v=it.v; if(it.su!=ver[u]||it.sv!=ver[v]) continue; if(it.c>maxerr) break; D c=cost(u,v); if(c<0) continue; if(c>it.c*1.0001+1e-18){pq.push({c,u,v,ver[u],ver[v]});continue;}
    shared(u,v,sh); vector<int> kill=sh; map<int,int> mp; for(int t:kill){int a=-1,b=-1;for(int j=0;j<3;j++){int w=tri[3*t+j];if(pg[w]==u)a=w;if(pg[w]==v)b=w;}mp[a]=b;}
    for(int t:kill){alive[t]=0;n--;} for(int t:vt[u]) if(alive[t]){ for(int j=0;j<3;j++) if(pg[tri[3*t+j]]==u) tri[3*t+j]=mp[tri[3*t+j]]; vt[v].push_back(t);} vt[u].clear(); for(int k=0;k<K;k++) q[(size_t)v*K+k]+=q[(size_t)u*K+k]; le=max(le,c);
    ver[u]++;ver[v]++; vector<int>&V=vt[v]; V.erase(remove_if(V.begin(),V.end(),[&](int t){return !alive[t];}),V.end()); nb(v,ring); vector<int> r2=ring; for(int r:r2){ver[r]++;} for(int r:r2){ vector<int> rr; nb(r,rr); for(int x:rr){push(r,x);push(x,r);} } }
  int o=0; for(int t=0;t<nt;t++) if(alive[t]){ if(o!=t){tri[3*o]=tri[3*t];tri[3*o+1]=tri[3*t+1];tri[3*o+2]=tri[3*t+2];} o++; } if(lasterr)*lasterr=le; return o; }
