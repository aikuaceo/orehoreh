// 장의 계절. 장을 여는 쪽(field.js)이 인물을 부르기 전에 한 번: setSeason(ch.env?.variant?.season)
// 옷을 따로 고르지 않은 배우는 그 계절의 옷을 입는다(배우 정의의 wear). 겨울 = 동료들의 털깃 외투와 장갑, 여름·봄·가을 = 우두머리의 홑옷
export const SEASON={now:''};
export const setSeason=s=>{ SEASON.now=s||'' };
