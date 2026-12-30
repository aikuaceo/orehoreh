// 화면 그림(종이, 산, 장의 작은 그림, 장비판, 사람 상반신)은 한 번만 받아 한 번만 푼다.
// css 의 배경 그림은 그 화면이 닫히면 브라우저가 놓아 버리고, 다음에 같은 화면을 열면 새 그림으로 다시 받아 다시 푼다. 앞서 푼 것은 곧바로 치워지지 않아
// 전투 하나를 지날 때마다 같은 그림이 30MB 씩 겹쳐 쌓였다(결과 → 기록 → 두루마리). 처음 쓰인 그림을 여기서 붙들어 두면 늘 그 한 장이 쓰인다.
// 붙드는 것은 받은 파일(모두 합쳐 몇 MB)뿐이다. 푼 그림을 둘지 버릴지는 브라우저가 정한다. 이야기 배경은 art.js 가 따로 맡는다.
const kept=new Map(), MINE=/\/(assets\/ui|assets\/chars\/(ally\/)?art|record_img|shared\/img)\/[^?]*\.(webp|png|jpg)/;
export const holdPicture=u=>{ if(kept.has(u)||!MINE.test(u)||/\/ui\/bg\//.test(u)) return; const im=new Image(); im.decoding='async'; im.src=u; kept.set(u,im) };
try{ new globalThis.PerformanceObserver(L=>{ for(const e of L.getEntries()) if(e.initiatorType==='css'||e.initiatorType==='img') holdPicture(e.name) }).observe({type:'resource',buffered:true}) }catch{ /* 옛 브라우저: 그냥 둔다 */ }
export const heldPictures=()=>kept.size;
