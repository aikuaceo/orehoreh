// 재는 도구가 스스로 먹는 메모리를 없앤다. 플레이라이트는 화면마다 Network.enable 을 한도 없이 켜는데, 크롬은 그때부터 받은 파일의 알맹이를
// 화면 과정 안에 200MB 까지 간직한다(검사 창의 '응답 보기'용). 그래서 새 전투를 열 때마다 '진짜 화면' 메모리가 늘어나는 것처럼 보인다.
// 쓰는 법: node --import ./art/g3_finish/nonet.mjs tools/perf/soak.mjs …   (요청이 오간 것은 그대로 적히고, 알맹이만 간직하지 않는다)
const js = JSON.stringify; let n = 0;
JSON.stringify = function (v, ...r) { if (v && typeof v === 'object' && v.method === 'Network.enable') { v = {...v, params: {...(v.params || {}), maxTotalBufferSize: 100000, maxResourceBufferSize: 50000}}; if (!n++) console.log('받은 파일을 간직하지 않게 하고 잽니다') } return js.call(this, v, ...r) };
