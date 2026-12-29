// 장을 지난 뒤의 큰 글씨. 물러난 싸움, 내준 고지를 이긴 것처럼 적지 않는다.
// 결과는 shared/campaign.js 의 result(win hold withdraw loss rescue ceasefire)를 따르고, 물러나거나 내준 싸움에는 그날의 결과 한 줄(resultText)을 함께 보여 준다.
const BY={win:'길을 열었습니다',hold:'지켜 냈습니다',withdraw:'물러나는 길을 지켰습니다',loss:'끝까지 뒤를 지켰습니다',rescue:'함께 바다를 건넜습니다',ceasefire:'총소리가 멎었습니다'};
const OWN={chuncheon:'엿새 동안 길을 막았습니다',hangang:'엿새 동안 강을 지켰습니다',jukmiryeong:'여섯 시간을 버텼습니다',jangsa:'해안 길을 막았습니다',chosan:'고리를 빠져나왔습니다',kunuri:'고갯길을 빠져나왔습니다',jangjin:'다리를 이어 길을 냈습니다',retreat14:'언 강을 함께 건넜습니다',seolmari:'사흘 밤을 버텼습니다',bulmo:'고지를 내주고 물러났습니다',nevada:'명령에 따라 물러났습니다',hill351:'고지는 북쪽에 남았습니다'};
export const headOf=b=>OWN[b?.id]||BY[b?.result]||BY.win;
export const factOf=b=>b&&(b.result==='withdraw'||b.result==='loss')?b.resultText:'';
