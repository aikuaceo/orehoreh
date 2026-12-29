// 전화기가 그림 기억(WebGL)을 거두어 갔을 때를 지켜본다. 다른 앱을 오래 쓰다 돌아오거나 기억이 모자라면 생기는 일이고, 그냥 두면 화면이 까맣게 남는다.
// watchGl(canvas,{lost,back,gone,wait}) -> 그만두기()
//   lost() 잃은 순간 · back() 돌려받았을 때(three 가 제 것을 먼저 추스른 뒤) · gone() 화면이 보이는 시간으로 wait 초가 지나도 돌아오지 않을 때
export function watchGl(canvas,{lost,back,gone,wait=3}={}){
  let id=0, t=0; const stop=()=>{ clearInterval(id); id=0 };
  const off=e=>{ e.preventDefault(); stop(); t=0; lost?.(); id=setInterval(()=>{ if(!document.hidden&&(t+=.25)>=wait){ stop(); gone?.() } },250) }, on=()=>{ stop(); back?.() };
  canvas.addEventListener('webglcontextlost',off); canvas.addEventListener('webglcontextrestored',on);
  return ()=>{ stop(); canvas.removeEventListener('webglcontextlost',off); canvas.removeEventListener('webglcontextrestored',on) };
}
