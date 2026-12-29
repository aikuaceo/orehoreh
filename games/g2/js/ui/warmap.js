// 작전 지도 그림: 입체 바탕(assets/ui/map/relief.webp) 위에 그날의 전선, 전투 표시를 그린다. 카메라가 전투를 따라 움직인다.
import * as K from '../../shared/korea.js';
const BOX={w:123.6,e:132.1,s:32.9,n:43.3}, MW=1800; const f0=K.fit({w:MW,h:1e5,pad:0,box:BOX}), R=Math.PI/180, merc=la=>Math.log(Math.tan(Math.PI/4+la*R/2))/R, KX=MW/(BOX.e-BOX.w), MH=Math.round((merc(BOX.n)-merc(BOX.s))*KX);
export const MAP={w:MW,h:MH,kmPx:K.kmToPx(1,{w:MW,h:MH,pad:0,box:BOX})};
export const XY=(lon,lat)=>[(lon-BOX.w)*KX,(merc(BOX.n)-merc(lat))*KX];
const day=s=>Date.parse(s+'T00:00:00Z')/864e5, iso=d=>new Date(d*864e5).toISOString().slice(0,10);
let img=null; const ready=new Promise(r=>{ img=new Image(); img.onload=()=>r(true); img.onerror=()=>r(false); img.src='./assets/ui/map/relief.webp' });
const path=(c,pts,close)=>{ pts.forEach((p,i)=>i?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1])); if(close) c.closePath() };
function smooth(c,p){ c.moveTo(p[0][0],p[0][1]); for(let i=1;i<p.length-1;i++){ const mx=(p[i][0]+p[i+1][0])/2,my=(p[i][1]+p[i+1][1])/2; c.quadraticCurveTo(p[i][0],p[i][1],mx,my) } const l=p.at(-1); c.lineTo(l[0],l[1]) }
const landP=K.COAST.filter(c=>c.kind!=='neighbor').map(c=>(c.ring||c.line).map(p=>XY(p[0],p[1]))); let landPath=null; const land2=()=>{ if(!landPath){ landPath=new Path2D(); for(const r of landP){ r.forEach((p,i)=>i?landPath.lineTo(p[0],p[1]):landPath.moveTo(p[0],p[1])); landPath.closePath() } } return landPath };
const cities=K.CITIES.filter(c=>c.rank<=2).map(c=>({...c,p:XY(...c.lonlat)})), small=K.CITIES.filter(c=>c.rank===3).map(c=>({...c,p:XY(...c.lonlat)})), seas=K.LABELS.map(l=>({...l,p:XY(...l.lonlat)}));

export function createWarMap({canvas, stage, battles}){
  const c=canvas.getContext('2d'); let W=0,H=0,D=1, cam={x:MW*.5,y:MH*.52,z:.2}, want={...cam}, date=day('1950-06-25'), dateTo=date, dateFrom=date, dT=1, dDur=1, t=0, dirty=true, marks=[], active=null, pulse=0, lit=null, keep=[], beat=0, spot=null; const patch=document.createElement('canvas');
  const bs=battles.map(b=>({id:b.id,p:XY(...b.lonlat),d:day(b.date.key)}));
  function size(w,h){ D=Math.min(devicePixelRatio||1,2); W=w; H=h; canvas.width=Math.round(w*D); canvas.height=Math.round(h*D); dirty=true }
  const zFor=km=>H/(km*K.kmToPx(1,{w:MW,h:MH,pad:0,box:BOX}));
  const api={ size, ready, get date(){ return iso(Math.round(date)) }, get label(){ return K.frontAt(iso(Math.round(date))).label },
    focus(id,{km=235,snap=false,dy=0}={}){ const b=bs.find(x=>x.id===id); if(!b) return; active=id; want={x:b.p[0],y:b.p[1]+dy,z:zFor(km)}; if(snap){ Object.assign(cam,want) } dirty=true },
    whole(snap){ want={x:MW*.465,y:MH*.50,z:H/(MH*.99)}; if(snap) Object.assign(cam,want); dirty=true },
    setDate(s,ms=900){ const d=day(s); if(ms<=0){ date=dateTo=d; dT=1; dirty=true; return } dateFrom=date; dateTo=d; dT=0; dDur=ms/1000 }, setMarks(m){ marks=m; dirty=true }, /* 큰 날짜와 단추가 놓인 자리: 그 위에는 도시 이름을 적지 않는다 */ avoid(l){ keep=l; dirty=true }, light(id,wait=.6){ lit={id,t:t+wait}; dirty=true },
    update(dt){ t+=dt; pulse+=dt; if(dT<1){ dT=Math.min(1,dT+dt/dDur); const k=dT<.5?2*dT*dT:1-(-2*dT+2)**2/2; date=dateFrom+(dateTo-dateFrom)*k; dirty=true } const k=1-Math.exp(-dt*4.2); for(const q of ['x','y']){ const d=want[q]-cam[q]; if(Math.abs(d)>.05){ cam[q]+=d*k; dirty=true } } const dz=want.z/cam.z; if(Math.abs(dz-1)>.0008){ cam.z*=dz**k; dirty=true } const fire=lit&&t<lit.t+1.3; if(dirty||fire){ draw(); beat=0 } else if(active&&spot&&(beat+=dt)>.04){ beat=0; c.setTransform(1,0,0,1,0,0); c.drawImage(patch,spot.x,spot.y); c.setTransform(D,0,0,D,0,0); beatRing() } dirty=false } };   // 가만히 있을 때는 고리가 뛰는 자리만 1초에 25번: 지도 전체는 움직일 때만 그린다
  function draw(){ const u=stage.u, z=cam.z, ox=W/2-cam.x*z, oy=H/2-cam.y*z, X=p=>[p[0]*z+ox,p[1]*z+oy]; c.setTransform(D,0,0,D,0,0); c.fillStyle='#14222a'; c.fillRect(0,0,W,H); if(img.complete&&img.naturalWidth) c.drawImage(img,ox,oy,MW*z,MH*z);
    const F=K.frontAt(iso(Math.round(date))), fl=F.line.map(p=>XY(p[0],p[1]));
    // 우리 쪽이 아닌 땅은 어둡게 가라앉힌다
    const T=()=>c.setTransform(D*z,0,0,D*z,D*ox,D*oy); c.save(); T(); c.clip(land2()); const so=K.southOf(F); const ring=(Array.isArray(so[0])&&typeof so[0][0]==='number'?so:(so.ring||so[0])).map(p=>XY(p[0],Math.max(31,Math.min(44.5,p[1])))); c.beginPath(); c.rect(-200,-200,MW+400,MH+400); path(c,ring,true); for(const P of F.pockets||[]) path(c,P.ring.map(p=>XY(p[0],p[1])),true); c.fillStyle='rgba(13,24,32,.56)'; c.fill('evenodd');
    c.beginPath(); path(c,ring,true); c.fillStyle='rgba(255,208,120,.07)'; c.fill(); c.restore();
    // 전선: 어두운 테두리 + 신호색 줄 + 북쪽으로 난 짧은 이빨
    const P=fl.map(X); c.lineJoin='round'; c.lineCap='round'; const line=(w,s,dash)=>{ c.beginPath(); smooth(c,P); c.lineWidth=w*u; c.strokeStyle=s; c.setLineDash(dash||[]); c.stroke(); c.setLineDash([]) }; c.save(); c.shadowColor='rgba(255,170,40,.55)'; c.shadowBlur=11*u*D; line(4.2,'rgba(30,16,2,.85)'); c.restore(); line(5.2,'rgba(24,14,4,.8)'); line(2.7,'#ffb02b');
    c.beginPath(); let acc=0; for(let i=1;i<P.length;i++){ const dx=P[i][0]-P[i-1][0], dy=P[i][1]-P[i-1][1], L=Math.hypot(dx,dy); acc+=L; if(acc>13*u){ acc=0; const nx=dy/L, ny=-dx/L, s=1; c.moveTo(P[i][0],P[i][1]); c.lineTo(P[i][0]+nx*6*u*s,P[i][1]+ny*6*u*s) } } c.lineWidth=2.2*u; c.strokeStyle='#ffb02b'; c.stroke();
    for(const k of F.pockets||[]){ c.beginPath(); path(c,k.ring.map(p=>X(XY(p[0],p[1]))),true); c.lineWidth=4.6*u; c.strokeStyle='rgba(24,14,4,.75)'; c.stroke(); c.lineWidth=2.3*u; c.strokeStyle='#ffb02b'; c.stroke() }
    // 이름
    c.textAlign='center'; c.textBaseline='middle'; const big=z*MW/W; const txt=(s,p,sz,col,al='center',f='700',ff="'Noto Sans KR'")=>{ c.font=`${f} ${sz*u}px ${ff},sans-serif`; c.textAlign=al; c.lineWidth=3*u; c.strokeStyle='rgba(12,18,20,.75)'; c.lineJoin='round'; c.strokeText(s,p[0],p[1]); c.fillStyle=col; c.fillText(s,p[0],p[1]) };
    for(const l of seas) if(l.kind==='sea'||l.name==='독도'||l.name==='울릉도'){ const p=X(l.p); if(p[0]>-40&&p[0]<W+40&&p[1]>-10&&p[1]<H+10) txt(l.name,p[1]&&l.kind==='sea'?p:[p[0],p[1]+8*u],l.kind==='sea'?12.5:9.5,'rgba(176,205,212,.62)','center','400',"'Gowun Batang'") }
    const near=active&&bs.find(b=>b.id===active); const shown=[]; const put=(q,w=0)=>{ if(shown.some(s=>Math.abs(s[0]-q[0])<54*u&&Math.abs(s[1]-q[1])<15*u)) return false; if(keep.some(k=>q[0]+w>k.l&&q[0]-4*u<k.r&&q[1]+9*u>k.t&&q[1]-9*u<k.b)) return false; shown.push(q); return true }; if(near){ const q=X(near.p); shown.push([q[0],q[1]-22*u],[q[0],q[1]]) }
    for(const s of cities){ const p=X(s.p); if(p[0]<-20||p[0]>W+20||p[1]<-10||p[1]>H+10) continue; if(s.rank===2&&big<1.9) continue; const w=(6+s.name.length*(s.rank===1?12.5:10.5))*u; if(p[0]<2*u||p[0]+w>W-2*u||!put(p,w)) continue; c.beginPath(); c.arc(p[0],p[1],(s.rank===1?2.8:2)*u,0,7); c.fillStyle='#e9efe6'; c.fill(); c.lineWidth=1.4*u; c.strokeStyle='rgba(12,18,20,.8)'; c.stroke(); txt(s.name,[p[0]+5.5*u,p[1]],s.rank===1?12.5:10.5,'#e6ede8','left') }
    // 전투 표시
    for(const m of marks){ const b=bs.find(x=>x.id===m.id); if(!b||m.id===active) continue; const p=X(b.p); if(p[0]<-12||p[0]>W+12||p[1]<-12||p[1]>H+12) continue; const fu=b.d>date+1; c.globalAlpha=fu?.42:1; if(m.state==='won') lamp(p,m.id,.8); pin(p,m.state,4.2*u); c.globalAlpha=1 }
    spot=null; if(near){ const p=X(near.p), r=Math.ceil(48*u*D), x=Math.round(p[0]*D)-r, y=Math.round(p[1]*D)-r; spot={x,y,p}; if(patch.width!==r*2) patch.width=patch.height=r*2; const q=patch.getContext('2d'); q.globalCompositeOperation='copy'; q.drawImage(canvas,-x,-y); beatRing() } }
  function beatRing(){ const u=stage.u, p=spot.p; { const k=(pulse*.7)%1, st=marks.find(m=>m.id===active)?.state; c.beginPath(); c.arc(p[0],p[1],(9+k*22)*u,0,7); c.lineWidth=2*u*(1-k); c.strokeStyle=`rgba(255,176,43,${(1-k)*.9})`; c.stroke(); c.beginPath(); c.arc(p[0],p[1],11*u,0,7); c.lineWidth=1.8*u; c.strokeStyle='#ffe2ad'; c.stroke(); for(let i=0;i<4;i++){ const a=i*Math.PI/2; c.beginPath(); c.moveTo(p[0]+Math.cos(a)*8*u,p[1]+Math.sin(a)*8*u); c.lineTo(p[0]+Math.cos(a)*16*u,p[1]+Math.sin(a)*16*u); c.stroke() } if(st==='won') lamp(p,active,1); pin(p,st,5*u) } }
  // 지켜 낸 곳에는 불이 켜진다. light(id) 를 부르면 그 자리의 불이 막 켜지는 모습부터 보인다
  function lamp(p,id,k){ const u=stage.u, a=lit&&lit.id===id?Math.max(0,Math.min(1,(t-lit.t)/1.2)):1; if(a<=0) return; const r=(15+30*(1-a)*(1-a))*u, e=k*Math.min(1,a*3)*(a<1?1.15-.15*a:1), g=c.createRadialGradient(p[0],p[1],0,p[0],p[1],r); g.addColorStop(0,`rgba(255,240,196,${Math.min(1,.95*e)})`); g.addColorStop(.32,`rgba(255,210,118,${Math.min(1,.42*e)})`); g.addColorStop(1,'rgba(255,190,84,0)'); c.fillStyle=g; c.beginPath(); c.arc(p[0],p[1],r,0,7); c.fill() }
  function pin(p,st,r){ const u=stage.u; c.beginPath(); c.arc(p[0],p[1],r,0,7); c.fillStyle=st==='won'?'#fff4d4':st==='next'?'#ffb02b':st==='open'?'#ffd58a':st==='news'?'#9fb1b4':'#5d6f75'; c.fill(); c.lineWidth=1.6*u; c.strokeStyle='rgba(10,16,18,.9)'; c.stroke() }
  return api;
}
