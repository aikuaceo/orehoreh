// 우리 게임의 아이콘. 모두 직접 그린 벡터이다. icon('duck') 은 SVG 글자열을 돌려준다.
const S = (b, vb='0 0 24 24') => `<svg viewBox="${vb}" class="ic" aria-hidden="true">${b}</svg>`;
const L = 'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"';
const F = 'fill="currentColor"';
export const ICONS = {
  // ---- 전투 ----
  pause: S(`<path ${F} d="M7 5h3.6v14H7zM13.4 5H17v14h-3.6z"/>`),
  play: S(`<path ${F} d="M7.5 4.6 19 12 7.5 19.4z"/>`),
  close: S(`<path fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="square" d="M6.5 6.5l11 11M17.5 6.5l-11 11"/>`),
  // 장전: 다섯 발 클립과 되감는 화살
  reload: S(`<g ${F}><path d="M17.2 11.2c-2 .3-3.2 2.4-3.2 5.3v9.2h6.4v-9.2c0-2.9-1.2-5-3.2-5.3z" transform="rotate(24 17 20)"/><path d="M13.7 27h6.9v2.1h-6.9z" transform="rotate(24 17 20)"/></g><g fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="butt"><path d="M8.2 28.6A12.6 12.6 0 0 1 15.4 7.8"/><path d="M25.8 11.4a12.6 12.6 0 0 1-7.2 20.8"/></g><path ${F} d="M14.2 3.6 21 7.6l-6.6 4.2zM19.8 36.4 13 32.4l6.6-4.2z"/>`,'0 0 34 40'),
  // 숙이기: 모래주머니 뒤 철모
  duck: S(`<g ${F}><path d="M9.2 14.2c0-4.7 3-7.8 7.3-7.8s7.3 3.1 7.3 7.8l1.6 1.2c.5.4.2 1.2-.4 1.2H8c-.6 0-.9-.8-.4-1.2z"/><path d="M2.6 20.3h8.8c1 0 1.6.6 1.6 1.7s-.6 1.7-1.6 1.7H2.6C1.6 23.7 1 23.1 1 22s.6-1.7 1.6-1.7zM16.3 20.3h11.4c1 0 1.6.6 1.6 1.7s-.6 1.7-1.6 1.7H16.3c-1 0-1.6-.6-1.6-1.7s.6-1.7 1.6-1.7zM5.3 25.5h11.2c1 0 1.6.6 1.6 1.7s-.6 1.7-1.6 1.7H5.3c-1 0-1.6-.6-1.6-1.7s.6-1.7 1.6-1.7zM21.4 25.5h7.4c1 0 1.6.6 1.6 1.7s-.6 1.7-1.6 1.7h-7.4c-1 0-1.6-.6-1.6-1.7s.6-1.7 1.6-1.7z"/></g>`,'0 0 32 34'),
  rise: S(`<g ${F}><path d="M9.2 9.2c0-4.2 2.9-7 6.8-7s6.8 2.8 6.8 7l1.5 1.1c.5.4.2 1.1-.4 1.1H8.1c-.6 0-.9-.7-.4-1.1z"/><path d="M11 13h10c-.3 3-2.3 5.1-5 5.1S11.3 16 11 13zM6 28.8c.4-5.2 3.6-8.6 6.7-9.3 1 .8 2 1.2 3.3 1.2s2.3-.4 3.3-1.2c3.1.7 6.3 4.1 6.7 9.3z"/></g>`,'0 0 32 32'),
  mortar: S(`<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 26.5h15"/><path d="M12.5 25l7.5-6.2"/></g><path ${F} d="M6 20.5 14.8 9l4.3 3.3L10.3 24z"/><path ${F} d="M20.3 3.8c1.9-.9 4-.8 5.7.3-.2 2-1.3 3.7-3.1 4.7l-1.3 2.1-3.3-2.5 1.9-1.6c-.4-1-.4-2 .1-3z"/>`,'0 0 30 30'),
  artillery: S(`<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12.5" cy="21" r="5"/><path d="M8.4 21.6 2.4 26.6M12.5 21h.01"/></g><path ${F} d="M7.6 17.6 9.4 14l2.7-.5L25.6 6.2l1.9 3.4-13.3 7.4-1 1.8z"/><path ${F} d="m14.4 8.6 5 8.7-2 1.2-5-8.7z"/>`,'0 0 30 30'),
  air: S(`<path ${F} d="M15 2.8c1 0 1.7 1.4 1.8 3.5l.2 3.5 10.4 3.8v2.7l-10.4-1.1-.5 7 3.5 1.9v1.8l-5-.7-5 .7v-1.8l3.5-1.9-.5-7L2.6 16.3v-2.7L13 9.8l.2-3.5c.1-2.1.8-3.5 1.8-3.5z"/>`,'0 0 30 30'),
  flare: S(`<g fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="M4.5 11.5C5 6.7 9.3 3.5 15 3.5s10 3.2 10.5 8c-1.7-1.2-3.6-1.2-5.2 0-1.6-1.2-3.6-1.2-5.3 0-1.7-1.2-3.7-1.2-5.3 0-1.6-1.2-3.5-1.2-5.2 0z"/><path d="M4.5 11.5 14 20M25.5 11.5 16 20M15 11.5V20"/></g><circle cx="15" cy="22" r="2.6" ${F}/><g stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M15 26.5v2M10.3 23.7l-1.7 1M19.7 23.7l1.7 1M11.7 26.4l-1 1.5M18.3 26.4l1 1.5"/></g>`,'0 0 30 30'),
  smoke: S(`<path ${F} d="M10.5 17.5h7v9.3c0 .7-.5 1.2-1.2 1.2h-4.6c-.7 0-1.2-.5-1.2-1.2zM11.5 14.7h5v2h-5z"/><g fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M14 12.7c-3 .3-5.3-1.2-5.3-3.6 0-2.2 1.8-3.6 3.9-3.4.5-2.2 2.5-3.5 4.7-3.1 2 .3 3.4 1.8 3.5 3.7 2.2-.1 3.7 1.3 3.7 3.2 0 2.1-1.7 3.5-4.3 3.2"/><path d="M14 12.7c1-.3 1.7-1.1 1.8-2.2"/></g>`,'0 0 30 30'),
  fire: S(`<g ${F}><path d="M15 3c-2.6 0-4.3 2.9-4.3 7.2V22h8.6V10.2C19.3 5.9 17.6 3 15 3z"/><path d="M10.2 23.6h9.6v3.2h-9.6z"/></g>`,'0 0 30 30'),
  breath: S(`<g ${L}><path d="M3 9.5h10.5c2 0 3.2-1.2 3.2-2.8S15.5 4 14 4c-1.3 0-2.3.8-2.6 2M3 13.5h15c1.9 0 3 1.2 3 2.7s-1.1 2.6-2.6 2.6c-1.3 0-2.2-.7-2.5-1.8M3 17.5h8"/></g>`),
  range: S(`<g ${L}><path d="M3 19h18M3 19V8M21 19v-5M7.5 19v-4M12 19v-7M16.5 19v-4"/></g>`),
  wind: S(`<g ${L}><path d="M3 8.5h11c1.8 0 2.9-1 2.9-2.4S15.9 3.8 14.6 3.8c-1 0-1.8.5-2.2 1.4M3 12.5h16M3 16.5h9"/></g>`),
  eye: S(`<path fill="none" stroke="currentColor" stroke-width="1.9" d="M2.5 12C5 7.7 8.3 5.7 12 5.7s7 2 9.5 6.3c-2.5 4.3-5.8 6.3-9.5 6.3S5 16.3 2.5 12z"/><circle cx="12" cy="12" r="3.2" ${F}/>`),
  binocular: S(`<path ${F} d="M6 3.5h4v4h4v-4h4v3.2l3 8.8v4.8c0 .7-.5 1.2-1.2 1.2h-5.1c-.7 0-1.2-.5-1.2-1.2V15h-3v5.3c0 .7-.5 1.2-1.2 1.2H4.2c-.7 0-1.2-.5-1.2-1.2v-4.8l3-8.8z"/>`),
  belt: S(`<g ${F}><path d="M4 9.5c0-2.5.7-5 1.7-5s1.7 2.5 1.7 5V18H4zM10.3 9.5c0-2.5.7-5 1.7-5s1.7 2.5 1.7 5V18h-3.4zM16.6 9.5c0-2.5.7-5 1.7-5s1.7 2.5 1.7 5V18h-3.4z"/><path d="M2.5 12.5h19v2.2h-19z"/></g>`),
  skip: S(`<path ${F} d="M4 5.5 11 12l-7 6.5zM11.5 5.5l7 6.5-7 6.5zM19 5.5h2v13h-2z"/>`),
  // ---- 사람과 표시 ----
  people: S(`<g ${F}><circle cx="8" cy="6.3" r="2.7"/><path d="M3 20.5c0-6.5 1.7-10.3 5-10.3s5 3.8 5 10.3z"/><circle cx="16.7" cy="8.7" r="2.2"/><path d="M13.8 20.5c.1-1.7-.1-4.4-.7-6.7.8-1.4 2-2.1 3.6-2.1 2.8 0 4.3 3.2 4.3 8.8z"/></g>`),
  star: S(`<path ${F} d="M12 2.6l2.75 6.15 6.7.7-5 4.5 1.4 6.6L12 17.2l-5.85 3.35 1.4-6.6-5-4.5 6.7-.7z"/>`),
  check: S(`<path fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="square" d="M5 12.5l4.7 4.7L19 7.5"/>`),
  lock: S(`<path fill="none" stroke="currentColor" stroke-width="2.2" d="M7.5 11V8a4.5 4.5 0 0 1 9 0v3"/><path ${F} d="M5 10.5h14v10H5z"/>`),
  supply: S(`<path ${F} d="M3 8.5h18v3.3H3zM4 13h16v7.5H4z"/><path fill="none" stroke="currentColor" stroke-width="1.8" d="M8 8.5V5.2h8v3.3"/><path fill="#0000" stroke="var(--icbg,#141c1f)" stroke-width="1.5" d="M12 13v7.5M9.5 16.7h5"/>`),
  // ---- 화면 ----
  back: S(`<path fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="square" stroke-linejoin="miter" d="M14.5 5 7.5 12l7 7"/>`),
  next: S(`<path fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="square" d="M9.5 5l7 7-7 7"/>`),
  up: S(`<path fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="square" d="M5 14.5l7-7 7 7"/>`),
  down: S(`<path fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="square" d="M5 9.5l7 7 7-7"/>`),
  gear: S(`<path ${F} fill-rule="evenodd" d="M10.2 2.5h3.6l.6 2.7c.6.2 1.2.5 1.7.9l2.6-.9 1.8 3.1-2 1.9a7 7 0 0 1 0 2l2 1.9-1.8 3.1-2.6-.9c-.5.4-1.1.7-1.7.9l-.6 2.7h-3.6l-.6-2.7a6.5 6.5 0 0 1-1.7-.9l-2.6.9-1.8-3.1 2-1.9a7 7 0 0 1 0-2l-2-1.9 1.8-3.1 2.6.9c.5-.4 1.1-.7 1.7-.9zM12 8.2a3.3 3.3 0 1 0 0 6.6 3.3 3.3 0 0 0 0-6.6z" transform="translate(0 .5)"/>`),
  book: S(`<path ${F} fill-rule="evenodd" d="M5 3h13.5v18H6.5A2.5 2.5 0 0 1 4 18.5V4.5C4 3.7 4.3 3 5 3zm1.7 14.2c-.7 0-1.2.5-1.2 1.1s.5 1.2 1.2 1.2H17v-2.3zM8 6.5v1.8h7V6.5z"/>`),
  map: S(`<path ${F} fill-rule="evenodd" d="M9 3.5 3 6v14.5L9 18l6 2.5 6-2.5V3.5L15 6zM8.3 6v10l-3.5 1.5v-10zM10 6l4.2 1.7v10L10 16zm6 1.7L19.2 6.3v10.2L16 17.9z"/>`),
  rifle: S(`<path ${F} d="M1 13.5l1.5-3.2h10.3l1-1.3H40v1.2h4v1.3H23l-1.2 1.2h-5.6l-.9 1.8h-2.6l.3-1.5-3.7.5-4.2 3.3H1z"/><path ${F} d="M13.5 4.5h12.5v2.6H13.5zM16 7h1.6v2.2H16zM22.2 7h1.6v2.2h-1.6z"/>`,'0 0 45 20'),
  town: S(`<path ${F} d="M12 3.2 1.8 9.3c1.5.2 2.5.1 3.5-.3V11H18.7V9c1 .4 2 .5 3.5.3zM5.5 12.5h13V20h-4.7v-4.7h-3.6V20H5.5z"/>`),
  hand: S(`<path ${F} d="M8.7 11V4.7a1.5 1.5 0 0 1 3 0V10h.8V6.2a1.4 1.4 0 0 1 2.8 0V11h.7V8.2a1.3 1.3 0 0 1 2.6 0v6.5c0 4-2.4 6.3-6 6.3-3 0-4.6-1.2-6.1-3.9l-2.7-4.8c-.9-1.7 1-3 2.3-1.6z"/>`),
  radio: S(`<path ${F} fill-rule="evenodd" d="M7 7.5h10.5c.8 0 1.5.7 1.5 1.5v11c0 .8-.7 1.5-1.5 1.5H7c-.8 0-1.5-.7-1.5-1.5V9c0-.8.7-1.5 1.5-1.5zm2 3v3.5h6.5v-3.5zm.2 6v2.5h1.8v-2.5zm3.8 0v2.5h1.8v-2.5z"/><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" d="M8.5 7.5 16 2"/>`),
  sound: S(`<path ${F} d="M3 9h4l5.5-4.5v15L7 15H3z"/><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M15.5 9c1.5 1.7 1.5 4.3 0 6M18.3 6.3c3 3.2 3 8.2 0 11.4"/>`),
  flag: S(`<path ${F} d="M5 3h1.8v18H5zM8 4.2c3-1.5 5 1.3 11 0v8.5c-6 1.3-8-1.5-11 0z"/>`),
  clock: S(`<path fill="none" stroke="currentColor" stroke-width="2" d="M12 4a8.5 8.5 0 1 0 0 17 8.5 8.5 0 0 0 0-17zM12 8v4.7l3 2M9.5 2h5"/>`),
  target: S(`<circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="12" cy="12" r="4.6" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="12" cy="12" r="1.7" ${F}/>`),
  wrench: S(`<path ${F} d="M20.8 7.3a5 5 0 0 1-6.5 5.3l-7.4 7.5a2.1 2.1 0 0 1-3-3l7.5-7.4a5 5 0 0 1 6.3-6.5l-2.9 2.9.4 2.3 2.3.4z"/>`),
  heart: S(`<path ${F} d="M12 20.5C5.5 16 3 12.6 3 8.9 3 6 5 4 7.6 4c1.8 0 3.4 1 4.4 2.6C13 5 14.6 4 16.4 4 19 4 21 6 21 8.9c0 3.7-2.5 7.1-9 11.6z"/>`),
  sun: S(`<circle cx="12" cy="12" r="4.6" ${F}/><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M12 2.6v2.6M12 18.8v2.6M2.6 12h2.6M18.8 12h2.6M5.4 5.4l1.8 1.8M16.8 16.8l1.8 1.8M18.6 5.4l-1.8 1.8M7.2 16.8l-1.8 1.8"/>`),
  dusk: S(`<path ${F} d="M6.2 16a5.8 5.8 0 0 1 11.6 0z"/><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M2.5 19.6h19M12 4.4v2.8M4.6 8.6l1.9 1.9M19.4 8.6l-1.9 1.9"/>`),
  ship: S(`<path ${F} d="M2.5 14.2h3.2l.9-3h3.1V8h1.6V4.2h1.4V8h2.2l1.5 3.2h2.2l.7 3h2.4l-2.3 4.9H5z"/><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" d="M2.6 21.4c1.6-1 3.1-1 4.7 0s3.1 1 4.7 0 3.1-1 4.7 0 3.1 1 4.7 0"/>`),
  moon: S(`<path ${F} d="M20.2 14.6A8.6 8.6 0 0 1 9.4 3.8a8.6 8.6 0 1 0 10.8 10.8z"/>`),
  tap: S(`<circle cx="12" cy="8" r="5.5" fill="none" stroke="currentColor" stroke-width="1.6" opacity=".55"/><path ${F} d="M10.3 8.3a1.7 1.7 0 0 1 3.4 0v5l3.8.9c1.2.3 1.9 1.3 1.7 2.5l-.7 4.8h-7.3l-3.7-5.5c-.7-1.1.6-2.4 1.7-1.7l1.1.8z"/>`),
};
export const icon = (n, cls='') => (ICONS[n]||'').replace('class="ic"', `class="ic ${cls}"`);

// 임무 종류 아이콘과 이름(아홉 가지. 함포 naval 도 고정 화기에 든다)
export const KINDS = {
  sniper:{name:'정밀 저격',icon:'target'}, escort:{name:'호송 보호',icon:'people'}, mounted:{name:'고정 화기',icon:'belt'}, spotting:{name:'포병 관측',icon:'binocular'}, naval:{name:'고정 화기',icon:'ship'},
  antitank:{name:'대전차',icon:'fire'}, night:{name:'밤 방어',icon:'flare'}, chain:{name:'연쇄 폭발',icon:'fire'}, defense:{name:'파상 공세 방어',icon:'flag'}, watch:{name:'쏘지 않는 임무',icon:'hand'},
  observe:{name:'포병 관측',icon:'binocular'}, wave:{name:'파상 공세 방어',icon:'flag'}, last:{name:'마지막 임무',icon:'hand'},
};

// 조준판: 눈금 고리 + 조준선 + 네 방향 화살. 크기는 CSS 가 정한다.
export function padSVG(){
  let ticks=''; for(let i=0;i<48;i++){ const a=i*7.5*Math.PI/180, maj=i%12===0, mid=i%6===0; if(maj) continue; const r0=mid?55.2:57, r1=59.6; ticks+=`M${(64+Math.cos(a)*r0).toFixed(2)} ${(64+Math.sin(a)*r0).toFixed(2)}L${(64+Math.cos(a)*r1).toFixed(2)} ${(64+Math.sin(a)*r1).toFixed(2)}` }
  const arrow=a=>`<path class="arr" transform="rotate(${a} 64 64)" d="M64 10.2 71.2 18.8H67.3L64 15.3 60.7 18.8H56.8z"/>`;
  return `<svg viewBox="0 0 128 128" class="pad-svg" aria-hidden="true"><defs><radialGradient id="padg" cx=".5" cy=".42" r=".62"><stop offset="0" stop-color="#1a2427" stop-opacity=".46"/><stop offset=".7" stop-color="#0b1113" stop-opacity=".66"/><stop offset="1" stop-color="#05090a" stop-opacity=".82"/></radialGradient></defs>
  <circle cx="64" cy="64" r="62" fill="url(#padg)"/><circle class="rim" cx="64" cy="64" r="62"/><path class="ticks" d="${ticks}"/><circle class="prog" cx="64" cy="64" r="57.6" pathLength="100"/>
  ${arrow(0)}${arrow(90)}${arrow(180)}${arrow(270)}
  <g class="xh"><path d="M64 35.5a28.5 28.5 0 0 1 28.5 28.5 28.5 28.5 0 0 1-28.5 28.5A28.5 28.5 0 0 1 35.5 64 28.5 28.5 0 0 1 64 35.5z" class="r1"/><circle cx="64" cy="64" r="15.5" class="r2"/><path class="ln" d="M64 28v21M64 79v21M28 64h21M79 64h21"/><path class="fine" d="M64 53v8M64 67v8M53 64h8M67 64h8"/><circle cx="64" cy="64" r="1.9" class="dot"/></g></svg>`;
}
// 사격 목표 표시: 붉은 두 겹 갈매기. 색약 모드는 CSS 변수로 색과 모양이 바뀐다.
export const chevronSVG = `<svg viewBox="0 0 40 40" class="chev" aria-hidden="true"><path class="o" d="M3.5 5.5h8.3L20 15.7 28.2 5.5h8.3L20 26z"/><path class="i" d="M10.5 21.5h5L20 27l4.5-5.5h5L20 35z"/></svg>`;
export const keepSVG = `<svg viewBox="0 0 40 44" class="keepm" aria-hidden="true"><path class="o" d="M20 2.5 36 9v12.5C36 31 29.5 38 20 41.5 10.5 38 4 31 4 21.5V9z"/><g class="i"><circle cx="15.5" cy="14.5" r="3.4"/><path d="M9.5 29.5c0-6.7 2-10.5 6-10.5s6 3.8 6 10.5z"/><circle cx="25.5" cy="17.3" r="2.7"/><path d="M22.7 29.5c.1-3-.2-5.4-1-7.6 1-1.1 2.2-1.6 3.8-1.6 3.2 0 5 3.3 5 9.2z"/></g></svg>`;
