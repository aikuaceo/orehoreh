// 영웅 기록: 실제로 참전한 분들의 공개 기록. (기록 담당)
// 규칙
//  - 나라가 공식으로 기리거나 백과사전에 실린, 돌아가신 분만 넣는다. 생사를 모르면 넣지 않는다.
//  - 군번, 주소, 가족, 사진, 묘역 번호는 넣지 않는다. 태어난 해와 돌아가신 해만 쓴다.
//  - A 이 전투의 공로로 훈장 / B 참전했고 훈장을 받았으나 어느 전투의 훈장인지 확인 중 / C 참전
//  - near:['전투 id'] 같은 무렵 가까운 곳에서 싸운 분(참전한 분이 아님), where·when 실제 싸운 곳과 때, battles:[] 는 마흔다섯 전투 밖에서 싸운 분
//  - source[].opened: 원문을 직접 열어 본 것은 true, 검색 요약으로만 본 것은 false (사람이 다시 볼 것)
//  - 고객의 자료로 바꿀 때: node tools/import_heroes.mjs 자료.csv  (<HEROES> 표시 사이만 다시 씁니다)
import {BATTLES, byId} from './campaign.js';
import {storiesOf} from './nations.js';

const DAY='2026-12-28';
const enc=id=>({name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/'+id,opened:true});
const gov=(name,url)=>({name,url,opened:false});
const mpva=n=>gov('국가보훈부 이달의 6·25전쟁영웅','https://mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo='+n);
const list=gov('국가보훈부 6·25전쟁영웅 목록','https://mpva.go.kr/mpva/contents.do?key=2134');
const press=id=>gov('국가보훈부 보도자료','https://www.korea.kr/briefing/pressReleaseView.do?newsId='+id);
const news=(name,url,opened=false)=>({name,url,opened});
const official=n=>({name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo='+n,opened:true});

/* <HEROES> */
export const HEROES=[
// ── 대한해협 해전
{id:'kim-changhak',name:'김창학',rank:'',unit:'해군 백두산함 조타수',born:1929,birthLabel:'출생지',hometown:'경기 평택',battles:['strait'],awardBattle:'strait',medal:'을지무공훈장',awardYear:1952,posthumous:true,level:'A',
 deeds:'크게 다치고도 배의 키를 놓지 않고 끝까지 조타수의 일을 해냈습니다. 그때 입은 상처로 6월 28일 숨졌습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2013-06',basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0010721',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'jeon-byeongik',name:'전병익',rank:'이등병조',unit:'해군 백두산함 3인치 포 장전수',born:1929,birthLabel:'출생지',hometown:'충북 음성',battles:['strait'],awardBattle:'strait',medal:'을지무공훈장',awardYear:1952,posthumous:true,level:'A',
 where:'대한해협',when:'1950년 6월 26일',key:'1950-06',
 deeds:'어두운 밤바다에서 배의 앞쪽 포에 포탄을 재는 일을 맡았습니다. 무장 수송선이 가라앉던 그 밤, 적의 포탄에 맞아 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2019-12',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46704',opened:true},{name:'국가보훈부 보도자료',url:'https://www.korea.kr/briefing/pressReleaseView.do?newsId=156363686',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
// ── 춘천·홍천 전투
{id:'noh-jonghae',name:'노종해',rank:'경위 (경감 추서)',unit:'춘천 내평지서장',born:1922,birthLabel:'출생지',hometown:null,battles:['chuncheon'],awardBattle:'chuncheon',medal:'충무무공훈장',awardYear:2014,posthumous:true,level:'A',
 deeds:'작은 지서를 지키던 경찰관들과 함께 북한군을 막아 부대가 준비할 시간을 벌고 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2014-06',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'국가보훈부 보도자료',url:'https://www.korea.kr/briefing/pressReleaseView.do?newsId=155968900',opened:false},{name:'강원일보',url:'https://www.kwnews.co.kr/article/201405301623464',opened:false}]},
{id:'cho-daljin',name:'조달진',rank:'일병',unit:'국군 제6사단 제19연대',born:1928,birthLabel:'출생지',hometown:'전남 순천',battles:['chuncheon'],awardBattle:'chuncheon',medal:'태극무공훈장',awardYear:2011,posthumous:true,level:'A',
 awardText:'홍천 말고개와 문경·점촌에서 세운 공로로 2011년 태극무공훈장이 추서됐습니다.',
 deeds:'6월 28일 홍천 말고개에서 특공대로 나서 북한군 자주포 대열을 멈춰 세웠습니다. 7월에는 문경과 점촌에서도 싸웠습니다.',
 fallen:false,died:2008,nation:'KR',honor:'2012-07',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'국가보훈부 보도자료',url:'https://www.korea.kr/briefing/pressReleaseView.do?newsId=155836865',opened:false},{name:'전쟁기념관 이달의 호국인물',url:'https://www.warmemo.or.kr:8443/Home/H50000/H50100/boardView?board_key=400',opened:false}]},
{id:'cho-munjong',name:'조문종',rank:'',unit:'국군 제6사단 제19연대',born:1932,birthLabel:'출생지',hometown:'전남 순천',battles:['chuncheon'],awardBattle:null,medal:'화랑무공훈장',awardYear:2023,posthumous:true,level:'B',
 awardText:'말고개와 문경에서 싸운 공로로 2023년 화랑무공훈장이 추서됐습니다.',
 deeds:'홍천 말고개에서 싸웠고, 7월 23일 문경에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'서울신문',url:'https://go.seoul.co.kr/news/newsView.php?id=20230731500088',opened:false}]},
{id:'im-butaek',name:'임부택',rank:'중령',unit:'국군 제6사단 제7연대장',born:1919,birthLabel:'출생지',hometown:null,battles:['chuncheon','chosan','yongmunsan','geumseong'],awardBattle:null,levels:{chuncheon:'B',chosan:'B',yongmunsan:'B',geumseong:'B'},medal:'태극무공훈장',awardYear:1954,posthumous:false,level:'B',
 where:'춘천 소양강',when:'1950년 6월 25일~27일',key:'1950-06',
 deeds:'전쟁이 나기 전부터 춘천 사람들과 함께 강가에 진지를 쌓았습니다. 그 진지에서 사흘을 버텨, 뒤의 부대가 한강에 줄을 세울 시간을 벌었습니다.',
 fallen:false,died:2001,nation:'KR',honor:'2018-06',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46669',opened:true},{name:'국가보훈부 보도자료',url:'https://www.korea.kr/briefing/pressReleaseView.do?newsId=156272591',opened:false},{name:'세계일보',url:'https://www.segye.com/newsView/20250705503511',opened:false}]},
{id:'kim-yongbae',name:'김용배',rank:'중령 (준장 추서)',unit:'국군 제6사단 제7연대 제1대대장',born:1921,birthLabel:'출생지',hometown:'경북 문경',battles:['chuncheon','chosan'],awardBattle:null,medal:'태극무공훈장',awardYear:null,posthumous:true,level:'B',
 deeds:'제1대대장으로 춘천 북쪽에서 북한군을 맞았습니다. 1951년 7월 양구에서 전사했습니다.',
 deedsBy:{chosan:'대대를 이끌고 희천을 지나 압록강 가의 초산까지 나아갔습니다. 1951년 7월 양구에서 전사했습니다.'},
 fallen:true,died:1951,nation:'KR',honor:'2014-07',basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0009948',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'lee-daeyong',name:'이대용',rank:'대위',unit:'국군 제6사단 제7연대 제1중대장',born:1925,birthLabel:'출생지',hometown:'황해 금천',battles:['chuncheon','chosan'],awardBattle:null,levels:{chuncheon:'B',chosan:'B'},medal:'충무무공훈장',awards:[['충무무공훈장',1950,false],['화랑무공훈장',1951,false]],awardYear:1950,posthumous:false,level:'B',
 where:'춘천, 음성 무극리, 압록강 초산',when:'1950년 6월 25일~10월 28일',key:'1950-06',
 deeds:'제1중대장으로 춘천을 지켰습니다. 무극리에서 다쳤다가 돌아와, 중대원들과 가장 먼저 압록강에 닿아 태극기를 꽂았습니다.',
 fallen:false,died:2017,nation:'KR',honor:'2023-12',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=253520',opened:true},{name:'국가보훈부 나라사랑배움터',url:'https://edu.mpva.go.kr/hero/patriDetail.do?heroNo=731',opened:false},{name:'세계일보',url:'https://www.segye.com/newsView/20231130517778',opened:false}]},
{id:'choi-yeongsu',name:'최영수',rank:'중령 (대령 추서)',unit:'국군 제6사단 제7연대 부연대장',born:1917,birthLabel:'출생지',hometown:null,battles:['chuncheon','chosan'],awardBattle:'chosan',levels:{chuncheon:'C',chosan:'A'},medal:'충무무공훈장',awardYear:1950,posthumous:true,level:'A',
 where:'강원 춘천, 평안북도 온정리',when:'1950년 6월과 10월',key:'1950-06',
 deeds:'춘천에서 모자란 박격포와 대전차포를 하나로 묶어 써서 사흘을 지켰습니다. 압록강까지 올라갔다가 온정리에서 포위된 부대를 다시 모으던 중 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2026-10',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=276140',opened:true}]},
{id:'lee-unsan',name:'이운산',rank:'소령',unit:'국군 제6사단 제2연대 제3대대장',born:null,birthLabel:'출생지',hometown:null,battles:['chuncheon'],awardBattle:null,levels:{chuncheon:'C'},medal:'을지무공훈장',awardYear:1950,posthumous:true,level:'B',
 near:['dabudong','angang'],where:'경북 군위 우보면 175고지와 203고지',when:'1950년 8월',key:'1950-08',
 deeds:'홍천에서 첫날부터 싸웠고, 군위에서 무너지던 연대의 뒤를 막아 주었습니다. 물러나던 길에 지뢰가 터져 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2025-08',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=267084',opened:true}]},
{id:'kim-yongha',name:'김용하',rank:'대위',unit:'국군 제6사단 제2연대 제1대대 중화기중대장',born:1926,birthLabel:'출생지',hometown:'경북 경주',battles:['chuncheon'],awardBattle:null,levels:{chuncheon:'C'},medal:'을지무공훈장',awardYear:1950,posthumous:true,level:'B',
 near:['daejeon'],where:'문경 이화령',when:'1950년 7월 16일',key:'1950-07',
 deeds:'대대가 고개를 내려가는 동안 능선과 골짜기를 뛰어다니며 엄호했습니다. 마지막까지 남아 전우들을 보내고 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2021-12',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=235866',opened:true}]},
// ── 한강 방어선 전투
{id:'lee-gyeongbok',name:'이경복',rank:'상사 (소위 추서)',unit:'공군',born:null,birthLabel:'출생지',hometown:null,battles:['hangang'],awardBattle:'hangang',medal:'충무무공훈장',awardYear:null,posthumous:true,level:'A',
 deeds:'백성흠 상사와 연락기를 타고 한강철교 부근의 북한군 전차를 살펴 알리다 6월 30일 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2016-06',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'대한민국 정책브리핑',url:'https://www.korea.kr/news/policyNewsView.do?newsId=148817214',opened:false},{name:'아주경제',url:'https://www.ajunews.com/view/20160530143448758',opened:false}]},
{id:'baek-seongheum',name:'백성흠',rank:'상사 (소위 추서)',unit:'공군',born:null,birthLabel:'출생지',hometown:null,battles:['hangang'],awardBattle:'hangang',medal:'충무무공훈장',awardYear:null,posthumous:true,level:'A',
 deeds:'이경복 상사와 연락기를 타고 한강철교 부근의 북한군 전차를 살펴 알리다 6월 30일 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2016-06',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'대한민국 정책브리핑',url:'https://www.korea.kr/news/policyNewsView.do?newsId=148817214',opened:false},{name:'아주경제',url:'https://www.ajunews.com/view/20160530143448758',opened:false}]},
{id:'kim-hongil',name:'김홍일',rank:'소장',unit:'시흥지구전투사령관, 뒤에 제1군단장',born:1898,birthLabel:'출생지',hometown:'평북 용천',battles:['hangang','pohang'],awardBattle:null,levels:{hangang:'B',pohang:'B'},medal:'태극무공훈장',awards:[['태극무공훈장',null,false],['을지무공훈장',null,false]],awardYear:null,posthumous:false,level:'B',
 where:'한강 남쪽 노량진·영등포',when:'1950년 6월 28일~7월 3일',key:'1950-06',
 deeds:'독립운동가였던 장군입니다. 흩어진 병사들을 길목에서 불러 모아 한강 남쪽에 줄을 세우고 여섯 날을 버텼습니다. 8월에는 제1군단장으로 포항을 지켰습니다.',
 fallen:false,died:1980,nation:'KR',honor:'2015-01',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://www.mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0011096',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0060954',opened:true}]},
{id:'jang-cheolbu',name:'장철부',rank:'소령',unit:'독립기갑연대 기병대대장',born:1921,birthLabel:'출생지',hometown:'평북 용천',battles:['hangang'],awardBattle:null,medal:'태극무공훈장',awardYear:2002,posthumous:true,level:'B',
 where:'한강, 공주, 청송',when:'1950년 6월~8월',key:'1950-06',
 deeds:'일본군에서 두 번 만에 탈출해 한국광복군이 됐던 사람입니다. 6·25전쟁에서는 말을 타고 싸운 마지막 기병대를 이끌었습니다. 한강을 건너는 적을 막았고, 공주에서는 적 한 개 대대를 물리쳤습니다. 1950년 8월 4일 청송에서 세상을 떠났습니다.',
 fallen:false,died:1950,nation:'KR',honor:'2020-06',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46717',opened:true}]},
{id:'kim-sin',name:'김신',rank:'중령',unit:'공군 비행단, 뒤에 제10전투비행전대장',born:1922,birthLabel:'출생지',hometown:null,battles:['hangang'],awardBattle:null,medal:'을지무공훈장',awardYear:null,posthumous:false,level:'B',
 where:'영등포·노량진 하늘과 평양 승호리철교',when:'1950년 7월 3일~1952년 1월',key:'1950-07',
 deeds:'일본에서 전투기를 넘겨받아 돌아온 이튿날부터 한강가의 하늘로 날아올랐습니다. 1952년에는 낮게 날아 다리를 맞히는 방법을 찾아내 승호리철교를 끊었습니다.',
 fallen:false,died:2016,nation:'KR',honor:'2018-01',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46659',opened:true}]},
// ── 대전 전투와 미카 129호
{id:'kim-jaehyeon',name:'김재현',rank:'기관사',unit:'대전철도국 기관사',born:1923,birthLabel:'출생지',hometown:'충남 논산',battles:['daejeon'],awardBattle:'daejeon',medal:'미국 국방장관 특별민간공로훈장',awardYear:2012,posthumous:true,level:'A',
 where:'대전역',when:'1950년 7월 19일',key:'1950-07',
 deeds:'북한군이 들어온 대전으로 미군 서른여 명과 기관차를 몰고 들어갔습니다. 빗발치는 총탄에 여덟 군데를 맞고 숨졌습니다.',
 fallen:true,died:1950,how:'순직',nation:'KR',honor:'2020-05',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46714',opened:true},{name:'대한민국 정책브리핑',url:'https://www.korea.kr/news/policyNewsView.do?newsId=148779781',opened:false},{name:'경남신문',url:'https://knnews.co.kr/news/articleView.php?idxno=1419193',opened:false}]},
{id:'george-libby',name:'조지 D. 리비',nameOrig:'George D. Libby',rank:'중사',unit:'미 제24사단 제3공병전투대대',born:1919,birthLabel:'출생지',hometown:'미국 메인주 브리지턴',battles:['daejeon'],awardBattle:'daejeon',medal:'미국 명예훈장',awardYear:1951,posthumous:true,level:'A',
 deeds:'대전을 빠져나오던 길에 부상한 전우들을 차에 태우고, 운전병을 몸으로 가려 지키다 전사했습니다.',
 fallen:true,died:1950,nation:'US',honor:'2017-07',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'국가보훈부 이달의 6·25전쟁영웅',url:'https://mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=5168',opened:false},{name:'미국 알링턴 국립묘지 기록',url:'https://www.arlingtoncemetery.net/?p=14310',opened:false}]},
{id:'william-dean',name:'윌리엄 F. 딘',nameOrig:'William F. Dean',rank:'소장',unit:'미국 제24사단장',born:1899,birthLabel:'출생지',hometown:'미국 일리노이주 칼라일',battles:['daejeon'],awardBattle:'daejeon',medal:'태극무공훈장',awards:[['미국 명예훈장',1951,false],['태극무공훈장',null,false]],awardYear:null,posthumous:false,level:'A',
 where:'대전 시내',when:'1950년 7월 20일~21일',key:'1950-07',
 deeds:'부대가 대전을 빠져나가는 동안 끝까지 남아 흩어진 병사들을 모으고 다친 이들을 도왔습니다. 산길을 헤매다 포로가 되었고, 정전 뒤에야 돌아왔습니다.',
 fallen:false,died:1981,nation:'US',honor:null,basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/William_F._Dean',opened:true}]},
{id:'hyeon-jaeyeong',name:'현재영',rank:'부기관사',unit:'대전철도국 부기관사',born:1928,birthLabel:'출생지',hometown:null,battles:['daejeon'],awardBattle:'daejeon',medal:'미국 국방장관 특별민간공로훈장',awardYear:2015,posthumous:true,level:'A',
 where:'대전역',when:'1950년 7월 19일',key:'1950-07',
 deeds:'김재현 기관사와 함께 기관차에 올랐습니다. 팔에 총탄을 맞고 쓰러졌지만 살아 돌아왔습니다.',
 fallen:false,died:2010,nation:'KR',honor:'2020-05',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46714',opened:true}]},
{id:'hwang-namho',name:'황남호',rank:'부기관사',unit:'대전철도국 부기관사',born:1928,birthLabel:'출생지',hometown:null,battles:['daejeon'],awardBattle:'daejeon',medal:'미국 국방장관 특별민간공로훈장',awardYear:2015,posthumous:true,level:'A',
 where:'대전역',when:'1950년 7월 19일',key:'1950-07',
 deeds:'동료들이 쓰러지자 기관차를 이어받아 옥천역까지 몰고 돌아왔습니다.',
 fallen:false,died:2006,nation:'KR',honor:'2020-05',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46714',opened:true}]},
// ── 마산 서쪽 방어 전투
{id:'ahn-changgwan',name:'안창관',rank:'',unit:'국군 해병대 중대장',born:1924,birthLabel:'출생지',hometown:null,battles:['haman','dosolsan'],awardBattle:null,medal:'을지무공훈장',awardYear:1952,posthumous:false,level:'B',
 deeds:'제7중대장으로 8월 3일 새벽 마산 진동리 고갯길에서 북한군 정찰대를 막았습니다.',
 deedsBy:{dosolsan:'해병 제1연대의 장교로 도솔산의 고지를 오르는 싸움에 참전했습니다.'},
 fallen:false,died:1971,nation:'KR',honor:'2011-08',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'뉴데일리(국가보훈처 발표)',url:'https://www.newdaily.co.kr/site/data/html/2011/07/29/2011072900043.html',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'robert-timmons',name:'로버트 L. 티몬스',nameOrig:'Robert L. Timmons',rank:'대위',unit:'미국 제25보병사단 제5연대전투단 중대장',born:1919,birthLabel:'출생지',hometown:null,battles:['haman'],awardBattle:'haman',medal:'미국 은성무공훈장',awardYear:1951,posthumous:true,level:'A',
 where:'경남 함안 서북산',when:'1950년 8월',key:'1950-08',
 deeds:'중대원 백여 명과 서북산을 지키다 전사했습니다. 그때 일곱 살이던 아들은 뒷날 주한미군 사령관이 되어 아버지가 싸운 산을 찾아왔습니다.',
 fallen:true,died:1950,nation:'US',honor:'2026-08',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=274738',opened:true},{name:'국가보훈부 이달의 6·25전쟁영웅',url:'https://mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46726',opened:false},{name:'코리아타임스',url:'https://www.koreatimes.co.kr/southkorea/20260731/late-us-captain-named-korean-war-hero-of-august',opened:false}]},
{id:'heo-jaechang',name:'허재창',rank:'경사',unit:'전라북도 경찰국 무주경찰서장',born:1923,birthLabel:'출생지',hometown:'전북 진안',battles:['haman'],awardBattle:null,medal:'',awardYear:null,posthumous:false,level:'C',
 where:'함안 여항면',when:'1950년 8월 25일',key:'1950-08',
 deeds:'의용경찰과 함께 무주에서 함안까지 물러나며 싸웠습니다. 여항면을 지키는 혼성 경찰의 한 사람으로 미국 제25사단, 국군과 함께 버티다 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2021-10',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=234896',opened:true}]},
{id:'kim-jeongdeuk',name:'김정득',rank:'경위',unit:'한국 경찰 화랑중대 소대장(미국 해병 제5연대 배속)',born:1924,birthLabel:'출생지',hometown:null,battles:['haman','incheon','jangjin','hungnam'],awardBattle:null,levels:{haman:'B',incheon:'B',jangjin:'B',hungnam:'B'},medal:'화랑무공훈장',awardYear:1954,posthumous:false,level:'B',
 where:'함안, 인천, 장진호 유담리, 흥남',when:'1950년 8월~12월',key:'1950-08',
 deeds:'경찰관들의 소대를 이끌고 미국 해병대와 함께 함안에서 인천, 장진호까지 갔습니다. 흥남에서는 피란민과 병사들이 배에 오를 길을 지켰습니다.',
 fallen:false,died:1983,nation:'KR',honor:'2026-12',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=277404',opened:true},{name:'재외동포신문 한민족센터',url:'https://www.koreancenter.or.kr/news/articleView.html?idxno=1446836',opened:false},{name:'한국일보',url:'https://www.hankookilbo.com/news/article/201906031447055708',opened:false}]},
{id:'william-thompson',name:'윌리엄 H. 톰프슨',nameOrig:'William H. Thompson',rank:'일병',unit:'미국 제25사단 제24연대 M중대',born:1927,birthLabel:'출생지',hometown:'미국 뉴욕',battles:['haman'],awardBattle:'haman',medal:'미국 명예훈장',awardYear:1951,posthumous:true,level:'A',
 where:'함안 서쪽',when:'1950년 8월 6일',key:'1950-08',
 deeds:'어둠 속에서 소대가 대열을 가다듬는 동안 길목에 기관총을 세웠습니다. 함께 물러나자는 전우들의 손을 마다하고 남아 모두가 빠져나갈 시간을 벌었습니다.',
 fallen:true,died:1950,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/William_Thompson_(Medal_of_Honor,_1950)',opened:true}]},
{id:'kim-seongeun',name:'김성은',rank:'중장',rankNote:'최종 계급',unit:'해병대 김성은부대장',born:1924,birthLabel:'출생지',hometown:'경남 창원',battles:['haman','seoul'],awardBattle:null,levels:{haman:'B',seoul:'B'},medal:'태극무공훈장',awardYear:1951,posthumous:false,level:'B',
 where:'함양·진주, 통영, 서울, 영덕',when:'1950년 7월 22일~1951년 2월',key:'1950-07',
 deeds:'남쪽 산길에서 북한군을 늦추고, 작은 배로 통영에 올라 마산으로 가는 길목을 지켰습니다. 서울을 되찾는 싸움에도 나섰습니다.',
 fallen:false,died:2007,nation:'KR',honor:'2023-08',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=250982',opened:true}]},
// ── 다부동 전투
{id:'cheon-bongsik',name:'천봉식',rank:'중위',unit:'공군 정찰비행대',born:1926,birthLabel:'출생지',hometown:'충북 옥천',battles:['dabudong'],awardBattle:null,medal:'충무무공훈장',awardYear:null,posthumous:true,level:'B',
 deeds:'연락기를 타고 마흔다섯 차례 정찰했습니다. 8월 15일 왜관 북쪽에서 제1사단을 돕는 전폭기를 이끌었고, 9월 1일 정찰하다 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0055892',opened:true}]},
{id:'song-hyoseok',name:'송효석',rank:'일등상사',unit:'국군 제1사단 제12연대 제3대대',born:1928,birthLabel:'출생지',hometown:'전남 강진',battles:['dabudong'],awardBattle:'dabudong',medal:'화랑무공훈장',awardYear:1950,posthumous:false,level:'A',
 where:'칠곡 수암산 369고지',when:'1950년 8월',key:'1950-08',
 awardText:'1950년 8월 칠곡 수암산에서 세운 공로로 1950년 화랑무공훈장을 받았습니다.',
 deeds:'고지 뒤에 숨은 전차 다섯 대를 찾아 로켓포를 들고 다가갔습니다. 네 대를 멈춰 세우고 한 대를 빼앗아 고지로 가는 길을 열었습니다.',
 fallen:false,died:2019,nation:'KR',honor:'2021-08',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=225617',opened:true}]},
// ── 포항 학도의용군 전투
{id:'lee-ugeun',name:'이우근',rank:'학도병',unit:'제3사단 학도의용군, 서울 동성중학교 3학년',born:null,birthLabel:'출생지',hometown:null,battles:['pohang'],awardBattle:null,medal:'',awardYear:null,posthumous:false,level:'C',
 where:'포항여자중학교 앞',when:'1950년 8월 11일',key:'1950-08',
 deeds:'군복도 군번도 없이 싸운 중학생입니다. 어머니께 쓴 편지를 부치지 못한 채 전사했습니다. "상추쌈이 먹고 싶습니다."',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'경북매일',url:'https://kbmaeil.com/article/201306280071070',opened:true},{name:'경북매일',url:'https://kbmaeil.com/article/202211020347224',opened:true},{name:'매일신문',url:'https://www.imaeil.com/page/view/2015121601385660949',opened:true}]},
// ── 안강·기계 전투
{id:'hong-jaegeun',name:'홍재근',rank:'일등병',unit:'국군 수도사단 제17연대',born:1928,birthLabel:'출생지',hometown:'대구',battles:['angang'],awardBattle:'angang',medal:'태극무공훈장',awardYear:1951,posthumous:true,level:'A',
 deeds:'8월 24일 비학산에서 김용식 일등병과 함께 맨 앞에서 기관총 자리로 다가가 열다섯 명을 사로잡았습니다. 9월 19일 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2013-05',basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0064366',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'kim-yongsik',name:'김용식',rank:'일등병',unit:'국군 수도사단 제17연대',born:null,birthLabel:'출생지',hometown:'경기 옹진',battles:['angang'],awardBattle:'angang',medal:'태극무공훈장',medals:['태극무공훈장','화랑무공훈장'],awardYear:1951,posthumous:true,level:'A',
 deeds:'8월 24일 비학산에서 홍재근 일등병과 함께 맨 앞에서 기관총 자리로 다가가 열다섯 명을 사로잡았습니다. 그 뒤 안강에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2017-09',basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0009956',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'kang-huijung',name:'강희중',rank:'일등상사',unit:'국군 수도사단 제18연대 제1중대',born:1926,birthLabel:'출생지',hometown:'전북 익산',battles:['angang'],awardBattle:'angang',medal:'화랑무공훈장',awardYear:1950,posthumous:true,level:'A',
 deeds:'8월 18일 밤 237고지를 지키는 싸움에서 앞장섰습니다. 9월 3일 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2014-08',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 이달의 6·25전쟁영웅',url:'https://mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=51485',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
// ── 낙동강 돌출부 전투(영산)
{id:'walton-walker',name:'월턴 H. 워커',nameOrig:'Walton H. Walker',rank:'중장 (대장 추서)',unit:'미 제8군 사령관',born:1889,birthLabel:'출생지',hometown:'미국 텍사스주 벨턴',battles:['nakdong'],awardBattle:null,medal:null,awardYear:null,posthumous:false,level:'C',
 deeds:'낙동강 방어선 전체를 이끌며 강이 뚫린 곳마다 예비대를 보냈습니다. 그해 12월 23일 교통사고로 숨졌습니다.',
 fallen:false,died:1950,nation:'US',honor:'2012-12',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'미 육군',url:'https://www.army.mil/article/116269',opened:false}]},
{id:'luther-story',name:'루서 H. 스토리',nameOrig:'Luther H. Story',rank:'일병',unit:'미국 제2사단 제9연대 A중대',born:1932,birthLabel:'출생지',hometown:'미국 조지아주 뷰나비스타',battles:['nakdong'],awardBattle:'nakdong',medal:'미국 명예훈장',awardYear:1951,posthumous:true,level:'A',
 where:'창녕 낙동강 돌출부 아곡',when:'1950년 9월 1일',key:'1950-09',
 deeds:'강을 건너오는 적을 보고, 다친 사수 대신 기관총을 잡았습니다. 자기도 다치자 전우들이 늦어질까 봐 홀로 남아 중대가 물러날 시간을 벌었습니다.',
 fallen:true,died:1950,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Luther_H._Story',opened:true}]},
{id:'loren-kaufman',name:'로런 R. 코프먼',nameOrig:'Loren R. Kaufman',rank:'중사',unit:'미국 제2사단 제9연대 G중대',born:1923,birthLabel:'출생지',hometown:'미국 오리건주 댈스',battles:['nakdong'],awardBattle:'nakdong',medal:'미국 명예훈장',awardYear:1951,posthumous:true,level:'A',
 where:'창녕 영산',when:'1950년 9월 4일~5일',key:'1950-09',
 deeds:'포위된 중대를 도우러 가던 길에 맨 앞에서 적의 줄을 흩뜨렸습니다. 빼앗긴 능선에도 가장 먼저 올랐습니다. 다섯 달 뒤 전사했습니다.',
 fallen:true,died:1951,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Loren_R._Kaufman',opened:true}]},
{id:'joseph-ouellette',name:'조지프 R. 울렛',nameOrig:'Joseph R. Ouellette',rank:'일병',unit:'미국 제2사단 제9연대 H중대',born:1930,birthLabel:'출생지',hometown:'미국 매사추세츠주 로웰',battles:['nakdong'],awardBattle:'nakdong',medal:'미국 명예훈장',awardYear:1951,posthumous:true,level:'A',
 where:'창녕 영산 낙동강 돌출부',when:'1950년 8월 31일~9월 3일',key:'1950-08',
 deeds:'둘러싸인 전우들에게 물을 가져다주려고 총알 속으로 달려 나갔습니다. 물통은 깨져 있었지만, 그 발걸음이 모두에게 힘이 됐습니다.',
 fallen:true,died:1950,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Joseph_R._Ouellette',opened:true}]},
// ── 장사상륙작전
{id:'munsanho-hwang-jaejung',name:'황재중',rank:'선장',unit:'문산호',born:null,birthLabel:'출생지',hometown:null,battles:['jangsa'],awardBattle:'jangsa',medal:'충무무공훈장',awardYear:2018,posthumous:true,level:'A',
 together:'munsanho',
 deeds:'학도병을 태운 문산호를 몰고 장사 앞바다로 나아갔다가 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'경북매일(해군 발표)',url:'https://www.kbmaeil.com/article/201906270254485',opened:true},{name:'한국일보',url:'https://www.hankookilbo.com/news/article/201806251631726672',opened:false}]},
{id:'munsanho-1',name:'이찬석',rank:'선원',unit:'문산호',born:null,birthLabel:'출생지',hometown:null,battles:['jangsa'],awardBattle:'jangsa',medal:'화랑무공훈장',awardYear:2019,posthumous:true,level:'A',
 together:'munsanho',
 deeds:'학도병을 태운 문산호에서 일하다 장사 앞바다에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'경북매일',url:'https://www.kbmaeil.com/article/201906270254485',opened:true}]},
{id:'munsanho-2',name:'이수용',rank:'선원',unit:'문산호',born:null,birthLabel:'출생지',hometown:null,battles:['jangsa'],awardBattle:'jangsa',medal:'화랑무공훈장',awardYear:2019,posthumous:true,level:'A',
 together:'munsanho',
 deeds:'학도병을 태운 문산호에서 일하다 장사 앞바다에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'경북매일',url:'https://www.kbmaeil.com/article/201906270254485',opened:true}]},
{id:'munsanho-3',name:'권수헌',rank:'선원',unit:'문산호',born:null,birthLabel:'출생지',hometown:null,battles:['jangsa'],awardBattle:'jangsa',medal:'화랑무공훈장',awardYear:2019,posthumous:true,level:'A',
 together:'munsanho',
 deeds:'학도병을 태운 문산호에서 일하다 장사 앞바다에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'경북매일',url:'https://www.kbmaeil.com/article/201906270254485',opened:true}]},
{id:'munsanho-4',name:'부동숙',rank:'선원',unit:'문산호',born:null,birthLabel:'출생지',hometown:null,battles:['jangsa'],awardBattle:'jangsa',medal:'화랑무공훈장',awardYear:2019,posthumous:true,level:'A',
 together:'munsanho',
 deeds:'학도병을 태운 문산호에서 일하다 장사 앞바다에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'경북매일',url:'https://www.kbmaeil.com/article/201906270254485',opened:true}]},
{id:'munsanho-5',name:'박시열',rank:'선원',unit:'문산호',born:null,birthLabel:'출생지',hometown:null,battles:['jangsa'],awardBattle:'jangsa',medal:'화랑무공훈장',awardYear:2019,posthumous:true,level:'A',
 together:'munsanho',
 deeds:'학도병을 태운 문산호에서 일하다 장사 앞바다에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'경북매일',url:'https://www.kbmaeil.com/article/201906270254485',opened:true}]},
{id:'munsanho-6',name:'윤은현',rank:'선원',unit:'문산호',born:null,birthLabel:'출생지',hometown:null,battles:['jangsa'],awardBattle:'jangsa',medal:'화랑무공훈장',awardYear:2019,posthumous:true,level:'A',
 together:'munsanho',
 deeds:'학도병을 태운 문산호에서 일하다 장사 앞바다에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'경북매일',url:'https://www.kbmaeil.com/article/201906270254485',opened:true}]},
{id:'munsanho-7',name:'안수용',rank:'선원',unit:'문산호',born:null,birthLabel:'출생지',hometown:null,battles:['jangsa'],awardBattle:'jangsa',medal:'화랑무공훈장',awardYear:2019,posthumous:true,level:'A',
 together:'munsanho',
 deeds:'학도병을 태운 문산호에서 일하다 장사 앞바다에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'경북매일',url:'https://www.kbmaeil.com/article/201906270254485',opened:true}]},
{id:'munsanho-8',name:'이영룡',rank:'선원',unit:'문산호',born:null,birthLabel:'출생지',hometown:null,battles:['jangsa'],awardBattle:'jangsa',medal:'화랑무공훈장',awardYear:2019,posthumous:true,level:'A',
 together:'munsanho',
 deeds:'학도병을 태운 문산호에서 일하다 장사 앞바다에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'경북매일',url:'https://www.kbmaeil.com/article/201906270254485',opened:true}]},
{id:'munsanho-9',name:'한시택',rank:'선원',unit:'문산호',born:null,birthLabel:'출생지',hometown:null,battles:['jangsa'],awardBattle:'jangsa',medal:'화랑무공훈장',awardYear:2019,posthumous:true,level:'A',
 together:'munsanho',
 deeds:'학도병을 태운 문산호에서 일하다 장사 앞바다에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'경북매일',url:'https://www.kbmaeil.com/article/201906270254485',opened:true}]},
{id:'munsanho-10',name:'김일수',rank:'선원',unit:'문산호',born:null,birthLabel:'출생지',hometown:null,battles:['jangsa'],awardBattle:'jangsa',medal:'화랑무공훈장',awardYear:2019,posthumous:true,level:'A',
 together:'munsanho',
 deeds:'학도병을 태운 문산호에서 일하다 장사 앞바다에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'경북매일',url:'https://www.kbmaeil.com/article/201906270254485',opened:true}]},
// ── 인천상륙작전
{id:'son-wonil',name:'손원일',rank:'중장',rankNote:'최종 계급',unit:'해군참모총장',born:1909,birthLabel:'출생지',hometown:'평남 강서',battles:['incheon'],awardBattle:null,medal:'태극무공훈장',awardYear:null,posthumous:false,level:'B',
 where:'인천',when:'1950년 9월',key:'1950-09',
 deeds:'광복 뒤 바다를 지킬 사람들을 모아 우리 해군을 세웠습니다. 인천상륙작전에는 해군참모총장으로 참가했습니다.',
 fallen:false,died:1980,nation:'KR',honor:'2012-09',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0030549',opened:true},{name:'국가보훈부 기념물 안내',url:'https://mpva.go.kr/mpva/contents.do?key=2141',opened:false}]},
{id:'im-byeongrae',name:'임병래',rank:'중위',unit:'해군본부 정보국 첩보대',born:null,birthLabel:'출생지',hometown:'부산',battles:['incheon'],awardBattle:'incheon',medal:'을지무공훈장',medals:['을지무공훈장','충무무공훈장'],awardYear:1954,posthumous:true,level:'A',
 deeds:'영흥도에 숨어들어 물길과 해안포의 자리를 살펴 알렸습니다. 상륙 하루 전 북한군에 포위되자 작전의 비밀을 지키고 숨졌습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2014-09',basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0047457',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'hong-siuk',name:'홍시욱',rank:'이등병조',unit:'해군본부 정보국 첩보대',born:1929,birthLabel:'출생지',hometown:null,battles:['incheon'],awardBattle:'incheon',medal:'을지무공훈장',awardYear:1954,posthumous:true,level:'A',
 deeds:'임병래 중위와 함께 영흥도에서 적의 배치를 살펴 알렸습니다. 상륙 하루 전 포위되자 작전의 비밀을 지키고 숨졌습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2014-09',basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0064227',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'kim-jonggi',name:'김종기',rank:'소령',unit:'해병 제2대대장',born:1926,birthLabel:'출생지',hometown:null,battles:['incheon','seoul'],awardBattle:null,levels:{incheon:'B',seoul:'B'},medal:'을지무공훈장',awardYear:1954,posthumous:false,level:'B',
 where:'인천, 서울',when:'1950년 9월',key:'1950-09',
 deeds:'대대를 이끌고 인천에 내려 시내를 지나고, 한강을 건너 동대문과 미아리까지 나아갔습니다. 이듬해 2월에는 다시 인천 해안에 내렸습니다.',
 fallen:false,died:2007,nation:'KR',honor:'2026-09',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=275361',opened:true},{name:'경북매일(국가보훈부 발표)',url:'https://kbmaeil.com/article/20260831500106',opened:true}]},
{id:'baldomero-lopez',name:'발도메로 로페스',nameOrig:'Baldomero Lopez',rank:'중위',unit:'미국 해병 제1사단 제5연대 제1대대 A중대',born:1925,birthLabel:'출생지',hometown:'미국 플로리다주 탬파',battles:['incheon'],awardBattle:'incheon',medal:'태극무공훈장',awards:[['미국 명예훈장',1951,true],['태극무공훈장',2023,true]],awardYear:2023,posthumous:true,level:'A',
 where:'인천 앞바다 상륙 해안',when:'1950년 9월 15일',key:'1950-09',
 deeds:'사다리를 타고 가장 먼저 해벽을 넘었고, 떨어뜨린 수류탄을 자기 몸으로 덮어 뒤의 부하들을 살렸습니다.',
 fallen:true,died:1950,nation:'US',honor:'2024-11',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=260646',opened:true},{name:'미 해군역사유산사령부',url:'https://www.history.navy.mil/browse-by-topic/people/namesakes/baldomero-lopez.html',opened:false},{name:'코리아타임스',url:'https://www.koreatimes.co.kr/amp/southkorea/politics/20230426/yoon-awards-top-military-medals-to-korean-war-heroes',opened:false}]},
{id:'william-shaw',name:'윌리엄 해밀턴 쇼',nameOrig:'William Hamilton Shaw',rank:'대위',unit:'미국 해군 정보장교, 미 해병 제5연대 배속',born:1922,birthLabel:'출생지',hometown:'평양',battles:['seoul','incheon'],awardBattle:'seoul',levels:{seoul:'A',incheon:'C'},medal:'을지무공훈장',awardYear:1956,posthumous:true,level:'A',
 where:'서울 녹번동',when:'1950년 9월 22일',key:'1950-09',
 deeds:'한국에서 태어난 선교사의 아들입니다. 박사 공부를 멈추고 자원해 서울로 가던 길, 녹번동에서 전사했습니다. 서울 양화진에 잠들어 있습니다.',
 fallen:true,died:1950,nation:'US',honor:'2026-09',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=275361',opened:true},{name:'경북매일(국가보훈부 발표)',url:'https://kbmaeil.com/article/20260831500106',opened:true},{name:'한국경제',url:'https://www.hankyung.com/article/2026083145411',opened:false},{name:'서울시 내 손안에 서울',url:'https://mediahub.seoul.go.kr/archives/2011521',opened:false}]},
{id:'lee-seongho',name:'이성호',rank:'중령',unit:'해군 삼각산함(PC-703) 함장',born:1926,birthLabel:'출생지',hometown:null,battles:['incheon'],awardBattle:null,medal:'충무무공훈장',awards:[['충무무공훈장',1952,false],['을지무공훈장',1952,false]],awardYear:null,posthumous:false,level:'B',
 where:'인천 앞바다 영흥도',when:'1950년 9월',key:'1950-09',
 deeds:'백두산함을 들여온 인수 요원이었고, 삼각산함 함장으로 영흥도에 고립된 아군을 구해 냈습니다.',
 fallen:false,died:2019,nation:'KR',honor:'2025-09',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=267540',opened:true}]},
{id:'go-gilhun',name:'고길훈',rank:'소령',unit:'해병 제1대대장',born:1922,birthLabel:'출생지',hometown:'함남 영흥',battles:['incheon','seoul','punchbowl'],awardBattle:null,levels:{incheon:'B',seoul:'B',punchbowl:'B'},medal:'을지무공훈장',awards:[['을지무공훈장',1952,false],['충무무공훈장',1953,false],['을지무공훈장',1954,false],['화랑무공훈장',1954,false]],awardYear:1952,posthumous:false,level:'B',
 near:['daejeon'],where:'군산·장항, 인천, 서울 연희고지, 김일성고지',when:'1950년 7월~9월, 1951년',key:'1950-07',
 deeds:'7월에 군산에 내려 적의 걸음을 늦추었고, 9월에는 대대를 이끌고 한강을 건너 연희고지에서 싸웠습니다. 이듬해 해안분지의 고지에서도 싸웠습니다.',
 fallen:false,died:1981,nation:'KR',honor:'2024-04',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=255986',opened:true}]},
{id:'oliver-smith',name:'올리버 P. 스미스',nameOrig:'Oliver P. Smith',rank:'소장',unit:'미국 해병대 제1사단장',born:1893,birthLabel:'출생지',hometown:'미국 텍사스주 메나드',battles:['incheon','jangjin','hungnam'],awardBattle:'jangjin',levels:{incheon:'C',jangjin:'A',hungnam:'C'},medal:'미국 수훈십자훈장',awardYear:1950,posthumous:false,level:'A',
 where:'함경남도 장진호',when:'1950년 11월 27일~12월 11일',key:'1950-11',
 deeds:'장비를 버리고 비행기로 빠져나가라는 제안을 거절했습니다. 다친 병사와 피란민까지 함께 영하 30도의 길 110km를 걸어 흥남에 닿았습니다.',
 fallen:false,died:1977,nation:'US',honor:'2021-11',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=235325',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'미 해병대학 역사부',url:'https://www.usmcu.edu/Research/Marine-Corps-History-Division/People/Whos-Who-in-Marine-Corps-History/Scannell-Upshur/General-Oliver-P-Smith/',opened:false}]},
{id:'park-jeongmo',name:'박정모',rank:'소위',unit:'국군 해병대 제2대대 제6중대 제1소대장',born:1927,birthLabel:'출생지',hometown:'전남 신안',battles:['seoul','incheon','dosolsan'],awardBattle:'seoul',levels:{seoul:'A',incheon:'B',dosolsan:'B'},medal:'을지무공훈장',awards:[['을지무공훈장',null,false],['충무무공훈장',null,false]],awardYear:null,posthumous:false,level:'A',
 where:'서울 중앙청',when:'1950년 9월 27일',key:'1950-09',
 deeds:'새벽에 소대원들과 중앙청으로 들어가, 석 달 만에 태극기를 다시 올렸습니다. 이듬해에는 도솔산을 올랐습니다.',
 fallen:false,died:2010,nation:'KR',honor:'2018-09',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46675',opened:true},{name:'국가보훈부 현충시설정보서비스',url:'https://mfis.mpva.go.kr/memorial/mfisMovementList.do?pageIndex=56',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'edward-forney',name:'에드워드 H. 포니',nameOrig:'Edward H. Forney',rank:'대령',unit:'미국 해병대, 제10군단 참모',born:1909,birthLabel:'출생지',hometown:'미국 콜로라도주 덴버',battles:['incheon','hungnam'],awardBattle:'hungnam',levels:{incheon:'B',hungnam:'A'},medal:'미국 공로훈장',awards:[['미국 공로훈장',1950,false],['미국 청동무공훈장',null,false]],awardYear:1950,posthumous:false,level:'A',
 where:'흥남',when:'1950년 12월',key:'1950-12',
 awardText:'1950년 포항상륙작전의 공로로 미국 공로훈장을, 흥남철수작전의 공로로 미국 청동무공훈장을 받았습니다.',
 deeds:'인천상륙작전의 계획을 세운 사람입니다. 흥남에서는 현봉학 박사와 함께 피란민을 태우자고 설득하고 배에 자리를 마련했습니다.',
 fallen:false,died:1965,nation:'US',honor:'2018-12',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46682',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'위키백과(영어)',url:'https://en.wikipedia.org/wiki/Edward_H._Forney',opened:false}]},
{id:'field-harris',name:'필드 해리스',nameOrig:'Field Harris',rank:'중장',rankNote:'최종 계급',unit:'미국 제1해병항공단장',born:1895,birthLabel:'출생지',hometown:null,battles:['incheon','seoul','jangjin'],awardBattle:null,levels:{incheon:'B',seoul:'B',jangjin:'B'},medal:'미국 수훈복무장',awardYear:null,posthumous:false,level:'B',
 where:'인천, 서울, 원산, 장진호',when:'1950년 9월~12월',key:'1950-09',
 deeds:'비행기로 해병들의 머리 위를 지켰습니다. 장진호에서는 아들 윌리엄이 지상에서 대대를 이끌다 실종됐습니다.',
 fallen:false,died:1967,nation:'US',honor:'2023-11',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=253031',opened:true}]},
// ── 형산강 도하 전투
{id:'yeon-jegeun',name:'연제근',rank:'이등중사',unit:'국군 제3사단 제22연대 분대장',born:null,birthLabel:'출생지',hometown:null,battles:['hyeongsan'],awardBattle:'hyeongsan',medal:'을지무공훈장',awardYear:1950,posthumous:true,level:'A',
 deeds:'9월 17일 분대원들과 강물을 헤치고 건너가 기관총 자리를 부수고 길을 열었습니다. 그때 입은 총상으로 숨졌습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2012-08',basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0036897',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
// ── 서울 수복
{id:'eugene-obregon',name:'유진 A. 오브레곤',nameOrig:'Eugene A. Obregon',rank:'일병',unit:'미국 해병 제1사단 제5연대 제3대대 G중대',born:1930,birthLabel:'출생지',hometown:'미국 캘리포니아주 로스앤젤레스',battles:['seoul'],awardBattle:'seoul',medal:'미국 명예훈장',awardYear:1951,posthumous:true,level:'A',
 where:'서울 시내',when:'1950년 9월 26일',key:'1950-09',
 deeds:'길에 쓰러진 전우를 보고 권총 한 자루를 들고 달려갔습니다. 상처를 싸매다 적이 다가오자 자기 몸으로 전우를 가렸고, 전우는 살아서 돌아갔습니다.',
 fallen:true,died:1950,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Eugene_A._Obregon',opened:true}]},
// ── 38선 돌파와 평양
{id:'charles-green',name:'찰스 H. 그린',nameOrig:'Charles H. Green',rank:'중령',unit:'왕립 호주연대 제3대대장',born:1919,birthLabel:'출생지',hometown:'호주 뉴사우스웨일스주 그래프턴',battles:['northward'],awardBattle:null,medal:'을지무공훈장',awardYear:2019,posthumous:true,level:'B',
 where:'평양, 정주',when:'1950년 10월',key:'1950-10',
 deeds:'대대를 이끌고 부산에 내려 평양과 정주까지 나아갔습니다. 정주 근처에서 포탄 파편에 크게 다쳐 11월 1일 서른 살에 숨졌고, 부산 유엔기념공원에 잠들었습니다.',
 fallen:true,died:1950,nation:'AU',honor:'2026-10',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=276140',opened:true},{name:'호주전쟁기념관',url:'https://www.awm.gov.au/exhibitions/korea/faces/green',opened:false},{name:'코리아중앙데일리',url:'https://www.koreajoongangdaily.com/korea/australian-army-officer-named-korean-war-hero-of-the-month-for-october/12897864',opened:false}]},
// ── 압록강 초산과 온정리·운산
{id:'emil-kapaun',name:'에밀 J. 카폰',nameOrig:'Emil J. Kapaun',rank:'대위',unit:'미국 제1기병사단 제8기병연대 군종신부',born:1916,birthLabel:'출생지',hometown:'미국 캔자스',battles:['chosan'],awardBattle:'chosan',medal:'태극무공훈장',awards:[['태극무공훈장',2021,true],['미국 명예훈장',2013,true]],awardYear:2021,posthumous:true,level:'A',
 where:'평안북도 운산',when:'1950년 11월',key:'1950-11',
 awardText:'2013년 미국 명예훈장이, 2021년 대한민국 태극무공훈장이 추서됐습니다.',
 deeds:'운산에서 포위됐을 때 달아나지 않고 부상병 곁에 남았습니다. 포로수용소에서도 밤마다 먹을 것을 구해 나누고 병든 이들을 돌보다 숨졌습니다.',
 fallen:false,died:1951,nation:'US',honor:'2023-05',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=248607',opened:true},{name:'코리아타임스',url:'https://www.koreatimes.co.kr/amp/southkorea/defense/20210728/rev-emil-kapaun-honored-for-heroism-during-korean-war',opened:false},{name:'미 육군',url:'https://www.army.mil/medalofhonor/kapaun',opened:false}]},
// ── 군우리 전투
{id:'tahsin-yazici',name:'타흐신 야즈즈',nameOrig:'Tahsin Yazıcı',rank:'준장',unit:'튀르키예 여단장',born:1892,birthLabel:'출생지',hometown:null,battles:['kunuri','gimnyangjang'],awardBattle:'kunuri',levels:{kunuri:'A',gimnyangjang:'B'},medal:'미국 은성무공훈장',awardYear:1950,posthumous:false,level:'A',
 where:'군우리와 용인 김량장리',when:'1950년 11월~1951년 1월',key:'1950-11',
 deeds:'군우리에서 여단을 이끌어 유엔군이 물러날 시간을 벌었습니다. 이듬해 1월에는 용인 김량장리와 151고지를 되찾았습니다.',
 fallen:false,died:1971,nation:'TR',honor:'2026-01',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=269702',opened:true},{name:'국가보훈부 이달의 6·25전쟁영웅',url:'https://mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=5286',opened:false},{name:'코리아타임스',url:'https://www.koreatimes.co.kr/opinion/20260310/turkish-gen-yazc-korean-war-hero',opened:false}]},
{id:'ralph-puckett',name:'랠프 퍼킷',nameOrig:'Ralph Puckett',rank:'중위',unit:'미 제8군 레인저중대장',born:1926,birthLabel:'출생지',hometown:'미국 조지아주 티프턴',battles:['kunuri'],awardBattle:'kunuri',medal:'태극무공훈장',medals:['태극무공훈장','미국 명예훈장'],awardYear:2023,posthumous:false,level:'A',
 awardText:'205고지 전투의 공로로 2021년 미국 명예훈장을, 2023년 대한민국 태극무공훈장을 받았습니다.',
 deeds:'군우리 싸움이 시작되던 11월 25일 밤, 청천강 북쪽 205고지에서 중대를 이끌고 여섯 차례 공격을 막다 크게 다쳤습니다.',
 fallen:false,died:2024,nation:'US',honor:null,basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Ralph_Puckett',opened:true},{name:'코리아타임스',url:'https://www.koreatimes.co.kr/amp/southkorea/politics/20230426/yoon-awards-top-military-medals-to-korean-war-heroes',opened:false},{name:'미 육군',url:'https://www.army.mil/medalofhonor/puckett',opened:false}]},
// ── 장진호 전투
{id:'douglas-drysdale',name:'더글러스 B. 드라이스데일',nameOrig:'Douglas B. Drysdale',rank:'중령',unit:'영국 해병 제41독립코만도 부대장',born:1916,birthLabel:'출생지',hometown:'영국 런던',battles:['jangjin'],awardBattle:'jangjin',medal:'을지무공훈장',awards:[['을지무공훈장',2021,true],['영국 무공훈장',1951,false],['미국 은성무공훈장',1955,false]],awardYear:2021,posthumous:true,level:'A',
 where:'장진호 하갈우리',when:'1950년 11월 말~12월',key:'1950-11',
 deeds:'영국·미국·한국 병사가 섞인 부대를 이끌고 막힌 길을 뚫어 하갈우리로 들어갔습니다. 총에 맞고도 멈추지 않아, 모두가 빠져나올 길목을 지켰습니다.',
 fallen:false,died:1990,nation:'GB',honor:'2022-12',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=244988',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'영국 코만도 참전용사회',url:'https://www.commandoveterans.org/node/5566',opened:false}]},
{id:'don-faith',name:'돈 C. 페이스 주니어',nameOrig:'Don C. Faith Jr.',rank:'중령',unit:'미국 제7사단 제32연대 제1대대장',born:1918,birthLabel:'출생지',hometown:'미국 인디애나주 워싱턴',battles:['jangjin'],awardBattle:'jangjin',medal:'미국 명예훈장',awardYear:1951,posthumous:true,level:'A',
 where:'함경남도 장진호 동쪽',when:'1950년 11월 27일~12월 1일',key:'1950-11',
 deeds:'다친 병사들을 실은 차들을 이끌고 얼어붙은 호숫가를 닷새 동안 헤쳐 나왔습니다. 길이 막힐 때마다 맨 앞에 섰고, 마지막 길목에서 쓰러졌습니다.',
 fallen:true,died:1950,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Don_C._Faith_Jr.',opened:true}]},
{id:'thomas-hudner',name:'토머스 J. 허드너 주니어',nameOrig:'Thomas J. Hudner Jr.',rank:'중위',unit:'미국 해군 제32전투비행대',born:1924,birthLabel:'출생지',hometown:'미국 매사추세츠주 폴리버',battles:['jangjin'],awardBattle:'jangjin',medal:'태극무공훈장',awards:[['미국 명예훈장',1951,false],['태극무공훈장',null,false]],awardYear:null,posthumous:false,level:'A',
 where:'함경남도 장진호 하늘',when:'1950년 12월 4일',key:'1950-12',
 deeds:'전우 제시 브라운 소위의 비행기가 눈 덮인 산에 떨어지자 자기 비행기를 곁에 내려앉혔습니다. 맨손으로 눈을 퍼 불길을 막으며 끝까지 구하려 했습니다.',
 fallen:false,died:2017,nation:'US',honor:null,basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Thomas_J._Hudner_Jr.',opened:true}]},
{id:'william-harris',name:'윌리엄 F. 해리스',nameOrig:'William F. Harris',rank:'중령',unit:'미국 해병 제1사단 제7연대 제3대대장',born:1918,birthLabel:'출생지',hometown:null,battles:['jangjin'],awardBattle:'jangjin',medal:'미국 해군 십자훈장',awardYear:null,posthumous:true,level:'A',
 where:'장진호에서 흥남으로 가는 길',when:'1950년 12월 7일',key:'1950-12',
 deeds:'물러나는 부대의 뒤를 지켜 많은 병사를 살렸습니다. 맨 앞에서 직접 소총을 들고 싸우다 돌아오지 못했습니다. 아버지도 같은 전장의 하늘을 맡고 있었습니다.',
 fallen:true,died:1950,how:'실종',nation:'US',honor:'2023-11',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=253031',opened:true}]},
// ── 흥남 철수
{id:'hyeon-bonghak',name:'현봉학',rank:'',unit:'미 제10군단 민사 고문',born:1922,birthLabel:'출생지',hometown:null,battles:['hungnam'],awardBattle:null,medal:'보국훈장 통일장',awardYear:2016,posthumous:true,level:'C',
 awardText:'2016년 보국훈장 통일장이 추서됐습니다. 싸움의 공로로 받는 무공훈장과는 다른 훈장입니다.',
 deeds:'부두에 모인 피란민을 배에 태워 달라고 미군 지휘관들에게 거듭 청했습니다.',
 fallen:false,died:2007,nation:'KR',honor:'2014-12',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'경향신문',url:'https://www.khan.co.kr/article/201612141007001',opened:false}]},
{id:'park-okgyu',name:'박옥규',rank:'대령',unit:'해군 압록강함 함장',born:1901,birthLabel:'출생지',hometown:'전남 여수',battles:['hungnam'],awardBattle:null,medal:'태극무공훈장',awardYear:1954,posthumous:false,level:'B',
 near:['strait'],where:'함경북도 성진 앞바다',when:'1950년 12월',key:'1950-12',
 deeds:'성진에 모인 국군 제3사단과 수도사단이 바다로 무사히 물러나도록 배로 지켜 주었습니다. 백두산함을 미국에서 몰고 온 함장이기도 합니다.',
 fallen:false,died:1971,nation:'KR',honor:'2026-11',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=276764',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0020964',opened:true},{name:'재외동포신문 한민족센터',url:'https://www.koreancenter.or.kr/news/articleView.html?idxno=1432143',opened:false}]},
{id:'leonard-larue',name:'레너드 라루',nameOrig:'Leonard LaRue',rank:'선장',unit:'미국 화물선 메러디스 빅토리호',born:1914,birthLabel:'출생지',hometown:null,battles:['hungnam'],awardBattle:'hungnam',medal:'을지무공훈장',awardYear:null,posthumous:false,level:'A',
 where:'흥남 부두와 거제도',when:'1950년 12월 22일~25일',key:'1950-12',
 awardText:'피란민을 살려 낸 공로로 을지무공훈장을 받았습니다.',
 deeds:'예순 명이 타는 화물선에서 무기와 짐을 내리고 피란민 만 4천여 명을 태웠습니다. 사흘 항해 동안 아기 다섯이 태어났고, 성탄절에 모두 거제도에 닿았습니다.',
 fallen:false,died:2001,nation:'US',honor:'2020-12',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46728',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'뉴스투데이',url:'https://news2day.co.kr/article/20200115146522',opened:false}]},
// ── 1·4 후퇴
{id:'dean-hess',name:'딘 E. 헤스',nameOrig:'Dean E. Hess',rank:'소령',rankNote:'최종 계급',unit:'미국 공군 바우트원 부대장',born:1917,birthLabel:'출생지',hometown:null,battles:['retreat14'],awardBattle:null,medal:'미국 은성무공훈장',awardYear:1950,posthumous:false,level:'B',
 where:'서울과 제주',when:'1950년 12월',key:'1950-12',
 deeds:'우리 공군 조종사들에게 전투기 타는 법을 가르쳤습니다. 1·4후퇴를 앞두고 전쟁고아 천여 명을 수송기에 태워 제주도로 옮겼습니다.',
 fallen:false,died:2015,nation:'US',honor:'2026-12',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=277404',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'재외동포신문 한민족센터',url:'https://www.koreancenter.or.kr/news/articleView.html?idxno=1446836',opened:false}]},
// ── 횡성·원주 전투
{id:'marinus-den-ouden',name:'마리누스 P. A. 덴 오우덴',nameOrig:'Marinus P. A. den Ouden',rank:'중령',unit:'유엔군 네덜란드 대대장',born:1909,birthLabel:'출생지',hometown:null,battles:['hoengseong'],awardBattle:'hoengseong',medal:'네덜란드 빌럼 군사훈장',awardYear:1951,posthumous:true,level:'A',
 where:'횡성',when:'1951년 2월 12일',key:'1951-02',
 deeds:'물러나는 국군을 지키며 전투를 지휘하다 전사했습니다.',
 fallen:true,died:1951,nation:'NL',honor:'2026-02',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=270358',opened:true},{name:'국가보훈부 보도자료',url:'https://www.korea.kr/briefing/pressReleaseView.do?newsId=156242529',opened:false},{name:'유엔군사령부',url:'https://www.unc.mil/News/News-Stories-Press-Release/Article/4486283/tribute-to-colonel-jaap-constandse-and-the-legacy-of-the-dutch-battalion/',opened:false}]},
{id:'charles-long',name:'찰스 R. 롱',nameOrig:'Charles R. Long',rank:'병장',unit:'미국 제2사단 제38연대 M중대',born:1923,birthLabel:'출생지',hometown:'미국 미주리주 캔자스시티',battles:['hoengseong'],awardBattle:'hoengseong',medal:'미국 명예훈장',awardYear:1952,posthumous:true,level:'A',
 where:'횡성 부근 300고지',when:'1951년 2월 12일',key:'1951-02',
 deeds:'물러나라는 명령이 내려오자 관측병인 자신이 남겠다고 했습니다. 무전기를 놓지 않고 박격포를 이끌어 중대가 빠져나갈 길을 지켰습니다.',
 fallen:true,died:1951,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Charles_R._Long',opened:true}]},
// ── 지평리 전투
{id:'ralph-monclar',name:'랄프 몽클라르',nameOrig:'Ralph Monclar',rank:'중령',unit:'유엔군 프랑스 대대장',born:1892,birthLabel:'출생지',hometown:null,battles:['jipyeongri'],awardBattle:'jipyeongri',medal:'미국 공로훈장',awardYear:1952,posthumous:false,level:'A',
 where:'양평 지평리',when:'1951년 2월',key:'1951-02',
 deeds:'중장이었지만 대대를 이끌려고 스스로 중령 계급장을 달고 한국에 왔습니다. 지평리에서 포위된 진지를 함께 지켰습니다.',
 fallen:false,died:1964,nation:'FR',honor:'2026-05',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=272201',opened:true},{name:'국가보훈부 이달의 6·25전쟁영웅',url:'https://mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=4363',opened:false},{name:'한국경제',url:'https://www.hankyung.com/article/2026043095021',opened:false}]},
{id:'paul-freeman',name:'폴 L. 프리먼',nameOrig:'Paul L. Freeman',rank:'대령',unit:'미 제2사단 제23연대장',born:1907,birthLabel:'출생지',hometown:null,battles:['jipyeongri'],awardBattle:null,medal:null,awardYear:null,posthumous:false,level:'C',
 deeds:'프랑스 대대와 함께 지평리에 둥근 진지를 치고 지켰습니다. 이 싸움에서 자신도 다쳤습니다.',
 fallen:false,died:1988,nation:'US',honor:'2013-02',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'워페어히스토리네트워크',url:'https://warfarehistorynetwork.com/article/freeman-hall-battle-of-chipyong-ni/',opened:false}]},
{id:'william-sitman',name:'윌리엄 S. 시트먼',nameOrig:'William S. Sitman',rank:'중사',unit:'미국 제2사단 제23연대 M중대',born:1923,birthLabel:'출생지',hometown:'미국 펜실베이니아주 벨우드',battles:['jipyeongri'],awardBattle:'jipyeongri',medal:'미국 명예훈장',awardYear:1952,posthumous:true,level:'A',
 where:'양평 지평리',when:'1951년 2월 14일',key:'1951-02',
 deeds:'진지 안으로 수류탄이 떨어지자 몸으로 덮어 곁에 있던 다섯 사람을 살렸습니다. 살아남은 전우들은 그 자리를 끝까지 지켰습니다.',
 fallen:true,died:1951,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/William_S._Sitman',opened:true}]},
// ── 문산 공수작전
{id:'a-g-rangaraj',name:'A. G. 란가라지',nameOrig:'A. G. Rangaraj',rank:'중령',unit:'인도 제60야전병원장',born:1916,birthLabel:'출생지',hometown:null,battles:['munsan'],awardBattle:null,medal:'인도 마하 비르 차크라 훈장',awardYear:1951,posthumous:false,level:'B',
 where:'문산과 여러 전선',when:'1950년 11월~1953년 2월',key:'1950-11',
 deeds:'의무대를 이끌고 문산에 낙하산으로 내려 다친 사람들을 돌봤습니다.',
 fallen:false,died:2009,nation:'IN',honor:'2026-03',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=271007',opened:true},{name:'코리아타임스',url:'https://www.koreatimes.co.kr/southkorea/defense/20200701/indian-army-officer-named-monthly-war-hero',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
// ── 임진강 설마리·율동 전투
{id:'james-carne',name:'제임스 P. 칸',nameOrig:'James P. Carne',rank:'중령',unit:'영국 글로스터 연대 제1대대장',born:1906,birthLabel:'출생지',hometown:'영국 콘월주 팰머스',battles:['seolmari'],awardBattle:'seolmari',medal:'영국 빅토리아 십자훈장',awardYear:1953,posthumous:false,level:'A',
 where:'파주 설마리',when:'1951년 4월 22~25일',key:'1951-04',
 deeds:'포위된 대대를 이끌고 사흘을 버텨 옆 부대가 물러날 시간을 벌었습니다.',
 fallen:false,died:1986,nation:'GB',honor:'2026-04',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=271510',opened:true},{name:'영국 국립육군박물관',url:'https://www.nam.ac.uk/explore/battle-imjin',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'conrado-yap',name:'콘라도 D. 얍',nameOrig:'Conrado D. Yap',rank:'대위',unit:'필리핀 제10대대전투단 특수중대장',born:1921,birthLabel:'출생지',hometown:null,battles:['seolmari'],awardBattle:'seolmari',medal:'태극무공훈장',awardYear:2018,posthumous:true,level:'A',
 where:'경기 연천 율동',when:'1951년 4월 22일~23일',key:'1951-04',
 deeds:'물러나라는 말을 듣고도, 남은 동료를 데려오겠다며 고지로 다시 올라갔습니다. 다친 두 사람을 구해 내려오던 길에 크게 다쳐 숨졌습니다.',
 fallen:true,died:1951,nation:'PH',honor:'2026-07',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=274030',opened:true},{name:'세계일보',url:'https://www.segye.com/newsView/20260630516987',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'henri-moreau-de-melen',name:'앙리 모로 드 믈랑',nameOrig:'Henri Moreau de Melen',rank:'소령',unit:'벨기에·룩셈부르크 대대',born:1902,birthLabel:'출생지',hometown:'벨기에 리에주',battles:['seolmari'],awardBattle:null,medal:null,awardYear:null,posthumous:false,level:'C',
 deeds:'국방장관에서 물러난 뒤 파병 대대에 지원했습니다. 임진강 북쪽 금굴산에서 중공군을 막았습니다.',
 fallen:false,died:1992,nation:'BE',honor:'2017-11',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'유엔 사진자료',url:'https://dam.media.un.org/asset-management/2AM9LOFOS0DB',opened:false}]},
{id:'philip-curtis',name:'필립 커티스',nameOrig:'Philip Curtis',rank:'중위',unit:'영국 글로스터셔연대 제1대대 A중대',born:1926,birthLabel:'출생지',hometown:'영국 플리머스',battles:['seolmari'],awardBattle:'seolmari',medal:'영국 빅토리아 십자훈장',awardYear:1953,posthumous:true,level:'A',
 where:'파주 임진강 설마리 148고지',when:'1951년 4월 23일',key:'1951-04',
 deeds:'소대를 이끌고 빼앗긴 고지를 되찾으러 나섰습니다. 크게 다치고도 다시 일어나 홀로 나아가 기관총 진지를 멈춰 세우고 전사했습니다.',
 fallen:true,died:1951,nation:'GB',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(영국 빅토리아 십자훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Philip_Curtis',opened:true}]},
// ── 가평 전투
{id:'james-stone',name:'제임스 R. 스톤',nameOrig:'James R. Stone',rank:'중령',unit:'캐나다 프린세스 패트리샤 경보병연대 제2대대장',born:1908,birthLabel:'출생지',hometown:null,battles:['gapyeong'],awardBattle:null,medal:'',awardYear:null,posthumous:false,level:'C',
 where:'가평 677고지',when:'1951년 4월 23일~25일',key:'1951-04',
 awardText:'이끌던 부대가 1951년 미국 대통령 부대표창을 받았습니다.',
 deeds:'고립된 채 거듭된 공격을 받으면서도 대대가 끝까지 진지를 지키도록 이끌었습니다.',
 fallen:false,died:2005,nation:'CA',honor:'2026-11',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=276764',opened:true},{name:'재외동포신문 한민족센터',url:'https://www.koreancenter.or.kr/news/articleView.html?idxno=1432143',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
// ── 용문산 전투와 파로호
{id:'yun-gilbyeong',name:'윤길병',rank:'소위',unit:'국군 제6사단 제2연대 소대장',born:1931,birthLabel:'출생지',hometown:'경북 경주',battles:['yongmunsan'],awardBattle:null,medal:'화랑무공훈장',awards:[['화랑무공훈장',1951,false],['충무무공훈장',1953,true]],awardYear:1951,posthumous:false,level:'B',
 near:['geumseong','hill351'],where:'경기 양평 용문산, 강원 인제 812고지',when:'1951년 5월, 1953년 6월',key:'1951-05',
 deeds:'초등학교 선생님이었습니다. 자원해 사창리와 용문산에서 싸웠고, 두 해 뒤 인제 812고지에서 중대장으로 끝까지 진지를 지키다 전사했습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2024-05',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=256420',opened:true}]},
// ── 도솔산 전투
{id:'kim-munseong',name:'김문성',rank:'소위 (중위 추서)',unit:'국군 해병 제1연대 제3대대 제9중대 제2소대장',born:1930,birthLabel:'출생지',hometown:'제주 서귀포',battles:['dosolsan'],awardBattle:'dosolsan',medal:'충무무공훈장',awardYear:1952,posthumous:true,level:'A',
 where:'양구 도솔산',when:'1951년 6월',key:'1951-06',
 deeds:'소대의 맨 앞에서 적의 진지 오십 미터 앞까지 올라가다 전사했습니다. 소대원들이 그 뒤를 이어 목표를 차지했습니다.',
 fallen:true,died:1951,nation:'KR',honor:'2019-06',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46694',opened:true},{name:'국가보훈부 보도자료',url:'https://www.korea.kr/briefing/pressReleaseView.do?newsId=156308566',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
// ── 피의 능선 전투
{id:'lee-hartell',name:'리 R. 하텔',nameOrig:'Lee R. Hartell',rank:'중위',unit:'미국 제2사단 제15포병대대 A포대',born:1923,birthLabel:'출생지',hometown:'미국 펜실베이니아주 필라델피아',battles:['bloodyridge'],awardBattle:'bloodyridge',medal:'미국 명예훈장',awardYear:1952,posthumous:true,level:'A',
 where:'양구 피의 능선 700고지 부근',when:'1951년 8월 27일',key:'1951-08',
 deeds:'어둠 속 능선에서 무전으로 포를 이끌었습니다. 한 손을 크게 다치자 다른 손으로 무전기를 쥐고, 마지막 순간까지 전우들 앞을 막아 주었습니다.',
 fallen:true,died:1951,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Lee_R._Hartell',opened:true}]},
{id:'edward-krzyzowski',name:'에드워드 C. 크시조프스키',nameOrig:'Edward C. Krzyzowski',rank:'대위',unit:'미국 제2사단 제9연대 B중대장',born:1914,birthLabel:'출생지',hometown:'미국 일리노이주 시카고',battles:['bloodyridge'],awardBattle:'bloodyridge',medal:'미국 명예훈장',awardYear:1952,posthumous:true,level:'A',
 where:'양구 피의 능선 700고지',when:'1951년 8월 31일~9월 3일',key:'1951-08',
 deeds:'사흘 동안 중대의 맨 앞에서 고지를 올랐습니다. 다치고도 후송을 마다하고, 다친 부하들이 먼저 내려가도록 뒤를 지켰습니다.',
 fallen:true,died:1951,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Edward_C._Krzyzowski',opened:true}]},
// ── 펀치볼 전투
{id:'kang-gilyeong',name:'강길영',rank:'소위 (중위 추서)',unit:'국군 해병 제1연대 제11중대',born:null,birthLabel:'출생지',hometown:null,battles:['punchbowl'],awardBattle:'punchbowl',medal:'충무무공훈장',awardYear:1953,posthumous:true,level:'A',
 deeds:'924고지를 오르다 중대장이 쓰러지자 앞에 나서서 중대를 이끌고, 끝내 전사했습니다.',
 fallen:true,died:1951,nation:'KR',honor:'2014-11',basis:'전사',checked:'2026-12-28',source:[{name:'아주경제(국가보훈처 발표)',url:'https://www.ajunews.com/view/20141031153628800',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
// ── 단장의 능선 전투
{id:'herbert-pililaau',name:'허버트 K. 필릴라아우',nameOrig:'Herbert K. Pililaau',rank:'일병',unit:'미국 제2사단 제23연대 C중대',born:1928,birthLabel:'출생지',hometown:'미국 하와이 와이아나에',battles:['heartbreak'],awardBattle:'heartbreak',medal:'미국 명예훈장',awardYear:1952,posthumous:true,level:'A',
 where:'양구 단장의 능선',when:'1951년 9월 17일',key:'1951-09',
 deeds:'탄약이 떨어져 소대가 물러날 때 혼자 남겠다고 했습니다. 마지막 탄을 다 쓴 뒤에도 자리를 떠나지 않아 전우들이 내려갈 시간을 벌었습니다.',
 fallen:true,died:1951,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Herbert_K._Pililaau',opened:true}]},
{id:'tony-burris',name:'토니 K. 버리스',nameOrig:'Tony K. Burris',rank:'중사',unit:'미국 제2사단 제38연대 L중대',born:1929,birthLabel:'출생지',hometown:'미국 오클라호마주 블랜처드',battles:['heartbreak'],awardBattle:'heartbreak',medal:'미국 명예훈장',awardYear:1952,posthumous:true,level:'A',
 where:'양구 단장의 능선 605고지',when:'1951년 10월 8일~9일',key:'1951-10',
 deeds:'두 번 다치고도 후송을 거절했습니다. 스스로 몸을 드러내 숨은 기관총의 자리를 알려 주었고, 중대는 그 길로 능선에 올랐습니다.',
 fallen:true,died:1951,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Tony_K._Burris',opened:true}]},
// ── 크리스마스고지 전투
{id:'lee-sunho',name:'이순호',rank:'대위 (소령 추서)',unit:'국군 제7사단 제3연대 제9중대장',born:1928,birthLabel:'출생지',hometown:'경기 개풍',battles:['christmas'],awardBattle:'christmas',medal:'을지무공훈장',medals:['을지무공훈장','충무무공훈장','화랑무공훈장'],awardYear:1952,posthumous:true,level:'A',
 awardText:'이 고지를 지킨 공로로 1952년 을지무공훈장이 추서됐습니다.',
 deeds:'이 고지에서는 이듬해에도 싸움이 이어졌습니다. 1952년 10월 13일 세 방향에서 포위되자 중대원들과 끝까지 맞서다 전사했습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2017-04',basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0044915',opened:true}]},
{id:'lee-seongga',name:'이성가',rank:'소장',rankNote:'최종 계급',unit:'국군 제8사단장, 뒤에 제7사단장',born:1922,birthLabel:'출생지',hometown:'만주',battles:['christmas'],awardBattle:null,medal:'태극무공훈장',awardYear:1953,posthumous:false,level:'B',
 near:['angang'],where:'영천',when:'1950년 9월',key:'1950-09',
 deeds:'제8사단을 지휘해 빼앗긴 영천을 되찾는 데 힘을 보탰습니다. 뒤에 제7사단을 이끌고 크리스마스 고지에서도 싸웠습니다.',
 fallen:false,died:1975,nation:'KR',honor:'2019-10',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46700',opened:true}]},
// ── 불모고지 전투
{id:'alberto-ruiz-novoa',name:'알베르토 루이스 노보아',nameOrig:'Alberto Ruiz Novoa',rank:'중령',unit:'콜롬비아 제2대 대대장',born:1917,birthLabel:'출생지',hometown:'콜롬비아 부카라망가',battles:['bulmo'],awardBattle:'bulmo',medal:'을지무공훈장',awardYear:1953,posthumous:false,level:'A',
 where:'연천 불모고지',when:'1953년 3월 23~25일',key:'1953-03',
 deeds:'어두운 비탈에서 사흘을 버티며 콜롬비아 대대와 미군 한 대대를 함께 지휘했습니다. 떠나기 며칠 전 대한민국의 을지무공훈장을 받았습니다.',
 fallen:false,died:2017,nation:'CO',honor:'2023-03',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=247215',opened:true},{name:'국가보훈부 보도자료',url:'https://www.korea.kr/briefing/pressReleaseView.do?newsId=156554953',opened:false},{name:'코리아타임스',url:'https://www.koreatimes.co.kr/southkorea/society/20230228/late-colombian-battalion-leader-named-korean-war-hero-of-the-month',opened:false}]},
// ── 수도고지 전투
{id:'kim-jaeho',name:'김재호',rank:'일등병',unit:'국군 수도사단 제26연대 제1대대 제3중대',born:1926,birthLabel:'출생지',hometown:'전남 광양',battles:['sudo','geumseong'],awardBattle:'sudo',levels:{sudo:'A',geumseong:'B'},medal:'을지무공훈장',awardYear:1953,posthumous:false,level:'A',
 where:'금성 앞 수도고지',when:'1952년 10월 6일',key:'1952-10',
 deeds:'포격에 무너진 진지에서 홀로 정신을 차리고 흙더미를 헤치고 나와, 밀려드는 적과 맞서 자리를 지켰습니다. 정전을 열이틀 앞두고 금성에서 전사했습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2019-07',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46696',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0010359',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'hong-changwon',name:'홍창원',rank:'소위',unit:'국군 수도사단 제26연대 제5중대 제1소대장',born:1932,birthLabel:'출생지',hometown:null,battles:['sudo'],awardBattle:'sudo',medal:'충무무공훈장',awards:[['충무무공훈장',1952,true],['화랑무공훈장',1954,true]],awardYear:1952,posthumous:true,level:'A',
 where:'김화 수도고지',when:'1952년 9월 6일~7일',key:'1952-09',
 deeds:'통신도 길도 끊기자 어둠 속으로 신호탄을 쏘아 올려 자기 진지에 포를 쏘아 달라고 했습니다. 소대원들과 함께 고지에 남았습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2021-09',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=233351',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0064451',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'gong-haedong',name:'공해동',rank:'하사',unit:'국군 수도사단 제1연대 배속 제21수색중대 기관총 사수',born:1931,birthLabel:'출생지',hometown:'경북 달성',battles:['sudo'],awardBattle:'sudo',medal:'을지무공훈장',awardYear:1952,posthumous:true,level:'A',
 where:'금성 앞 수도고지',when:'1952년 9월 13일',key:'1952-09',
 deeds:'새벽 어둠 속에 다섯 갈래로 올라오는 적을 기관총으로 막았습니다. 여러 발을 맞고도 마지막까지 방아쇠를 놓지 않았습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2019-09',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46701',opened:true}]},
// ── 백마고지 전투
{id:'kang-seungu',name:'강승우',rank:'소위',unit:'국군 제9사단 제30연대 제1중대 소대장',born:null,birthLabel:'출생지',hometown:'제주',battles:['baekma'],awardBattle:'baekma',medal:'을지무공훈장',awardYear:1953,posthumous:true,level:'A',
 deeds:'10월 12일 안영권, 오규봉 일병과 함께 폭약을 들고 기관총 자리로 뛰어들어 길을 열고 전사했습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2014-10',basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0001255',opened:true}]},
{id:'ahn-yeonggwon',name:'안영권',rank:'일병 (하사 추서)',unit:'국군 제9사단 제30연대 제1중대',born:1929,birthLabel:'출생지',hometown:'전북 김제',battles:['baekma'],awardBattle:'baekma',medal:'을지무공훈장',awardYear:1953,posthumous:true,level:'A',
 deeds:'10월 12일 강승우 소위, 오규봉 일병과 함께 폭약을 들고 기관총 자리로 뛰어들어 길을 열고 전사했습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2014-10',basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0034906',opened:true}]},
{id:'oh-gyubong',name:'오규봉',rank:'일병 (하사 추서)',unit:'국군 제9사단 제30연대 제1중대',born:1928,birthLabel:'출생지',hometown:'충남 천안',battles:['baekma'],awardBattle:'baekma',medal:'을지무공훈장',awardYear:1953,posthumous:true,level:'A',
 deeds:'10월 12일 강승우 소위, 안영권 일병과 함께 폭약을 들고 기관총 자리로 뛰어들어 길을 열고 전사했습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2014-10',basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0038126',opened:true}]},
{id:'lee-seongdeok',name:'이성덕',rank:'소위 (중위 추서)',unit:'국군 제9사단 제30연대 제11중대 소대장',born:1929,birthLabel:'출생지',hometown:'평안남도',battles:['baekma'],awardBattle:'baekma',medal:'을지무공훈장',awards:[['을지무공훈장',1952,true],['화랑무공훈장',1954,true]],awardYear:1952,posthumous:true,level:'A',
 where:'백마고지 앞 화랑고지',when:'1952년 10월',key:'1952-10',
 deeds:'백마고지로 오는 길목인 화랑고지에서 포위된 채 소대원들을 다독이며 버티다 전사했습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2024-12',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=261329',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0044720',opened:true},{name:'서울신문',url:'https://m.seoul.co.kr/news/2024/11/30/20241130500001',opened:false}]},
{id:'kim-gyeongjin',name:'김경진',rank:'소령 (중령 추서)',unit:'국군 제9사단',born:null,birthLabel:'출생지',hometown:null,battles:['baekma'],awardBattle:'baekma',medal:'태극무공훈장',awardYear:1954,posthumous:true,level:'A',
 deeds:'백마고지를 되찾는 싸움에서 부대를 이끌다 전사했습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2017-10',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 나라사랑배움터',url:'https://edu.mpva.go.kr/notice/human/independentDetail.do?bsrlNo=1452',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'roland-gavriloff',name:'롤랑 가브릴로프',rank:'중사',unit:'유엔군 프랑스 대대 공병소대장',born:1926,birthLabel:'출생지',hometown:'프랑스 암네빌',battles:['baekma'],awardBattle:'baekma',medal:'프랑스 레지옹 도뇌르 훈장',awardYear:null,posthumous:true,level:'A',
 where:'철원 화살머리고지',when:'1952년 10월 6일',key:'1952-10',
 deeds:'백마고지 옆 화살머리고지의 맨 앞 초소를 지켰습니다. "걱정하지 마십시오, 대대장님. 버텨낼 것입니다." 이 무전을 마지막으로 남기고 전사했습니다.',
 fallen:true,died:1952,nation:'FR',honor:'2025-07',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=266397',opened:true},{name:'세계일보',url:'https://www.segye.com/newsView/20250630515522',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'jeong-rakgu',name:'정락구',rank:'소위',unit:'국군 제9사단 제28연대 제11중대 소대장',born:1928,birthLabel:'출생지',hometown:'충북 괴산',battles:['baekma'],awardBattle:'baekma',medal:'을지무공훈장',awards:[['을지무공훈장',1953,true],['미국 수훈십자훈장',1953,true],['화랑무공훈장',1952,false]],awardYear:1953,posthumous:true,level:'A',
 where:'철원 백마고지',when:'1952년 10월 13일~14일',key:'1952-10',
 deeds:'맨 앞에서 기관총 진지로 달려가 수류탄으로 멈춰 세웠습니다. 날아온 수류탄을 몸으로 막아 소대원들을 살리고 전사했습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2022-01',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=236521',opened:true}]},
// ── 저격능선 전투
{id:'loring',name:'찰스 J. 로링 주니어',nameOrig:'Charles J. Loring Jr.',rank:'소령',unit:'미국 공군 제80전투폭격비행대대',born:1918,birthLabel:'출생지',hometown:'미국 메인주 포틀랜드',battles:['jeogyeok'],awardBattle:'jeogyeok',medal:'태극무공훈장',awards:[['미국 명예훈장',1954,true],['태극무공훈장',2024,true]],awardYear:2024,posthumous:true,level:'A',
 where:'철원 김화 저격능선',when:'1952년 11월 22일',key:'1952-11',
 deeds:'지상군을 겨누던 포병 진지로 내려가다 비행기가 맞았습니다. 뛰어내리는 대신 그 진지로 기수를 돌려 아래의 병사들을 지켰습니다.',
 fallen:true,died:1952,nation:'US',honor:'2025-11',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=268629',opened:true}]},
{id:'kang-duhyeong',name:'강두형',rank:'소령',unit:'국군 제2사단 제17연대 제2대대장',born:1930,birthLabel:'출생지',hometown:'충남 보령',battles:['jeogyeok'],awardBattle:'jeogyeok',medal:'미국 은성무공훈장',awards:[['미국 은성무공훈장',1953,false],['을지무공훈장',1952,false]],awardYear:1953,posthumous:false,level:'A',
 where:'김화 저격능선 A고지',when:'1952년 10월 15일~16일',key:'1952-10',
 awardText:'이 전투의 공로로 1953년 미국 은성무공훈장을 받았습니다. 전쟁 중의 공적으로 을지·충무·화랑무공훈장도 받았습니다.',
 deeds:'밤사이 두 번 주인이 바뀐 고지였습니다. 소대가 흩어지고 소대장마저 다치자 대대장이 맨 앞에 서서 새벽에 다시 찾았습니다.',
 fallen:false,died:1977,nation:'KR',honor:'2022-03',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=238622',opened:true}]},
// ── 포크찹고지 전투
{id:'daniel-schoonover',name:'대니얼 D. 스쿠노버',nameOrig:'Daniel D. Schoonover',rank:'상병',unit:'미국 제7사단 제13공병대대 A중대',born:1933,birthLabel:'출생지',hometown:'미국 아이다호주 보이시',battles:['porkchop'],awardBattle:'porkchop',medal:'미국 명예훈장',awardYear:1955,posthumous:true,level:'A',
 where:'연천 포크찹고지',when:'1953년 7월 8일~10일',key:'1953-07',
 deeds:'공병이었지만 총을 들고 보병과 함께 고지를 올랐습니다. 중대가 교대한 뒤에도 스스로 남아 전우들 곁을 지키다 전사했습니다.',
 fallen:true,died:1953,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Daniel_D._Schoonover',opened:true}]},
// ── 해리 전초 전투
{id:'ola-mize',name:'올라 L. 마이즈',nameOrig:'Ola L. Mize',rank:'병장',unit:'미국 제3사단 제15연대 K중대',born:1931,birthLabel:'출생지',hometown:'미국 앨라배마주 앨버트빌',battles:['harry'],awardBattle:'harry',medal:'미국 명예훈장',awardYear:1954,posthumous:false,level:'A',
 where:'철원 해리 전초',when:'1953년 6월 10일~11일',key:'1953-06',
 deeds:'포탄 속을 뚫고 나가 앞쪽 초소의 다친 전우를 데려왔습니다. 세 번이나 폭발에 넘어지고도 일어나 참호를 오가며 탄약과 용기를 나눠 주었습니다.',
 fallen:false,died:2014,nation:'US',honor:null,basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Ola_L._Mize',opened:true}]},
{id:'charles-johnson',name:'찰스 R. 존슨',nameOrig:'Charles R. Johnson',rank:'일병',unit:'미국 제3사단 제15연대 B중대',born:1932,birthLabel:'출생지',hometown:null,battles:['harry'],awardBattle:'harry',medal:'미국 명예훈장',awardYear:2025,posthumous:true,level:'A',
 where:'철원 해리 전초',when:'1953년 6월 11일~12일',key:'1953-06',
 deeds:'포탄에 다친 몸으로 더 크게 다친 전우들을 벙커로 옮겼습니다. 내가 막고 있겠다는 말을 남기고 밖으로 나가 열 명 가까운 전우를 살렸습니다.',
 fallen:true,died:1953,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Charles_R._Johnson_(soldier)',opened:true}]},
// ── 351고지 전투
{id:'yu-chigon',name:'유치곤',rank:'준장',rankNote:'최종 계급',unit:'공군 강릉기지 전투조종사',born:1927,birthLabel:'출생지',hometown:'대구 달성',battles:['hill351'],awardBattle:null,medal:'을지무공훈장',awards:[['을지무공훈장',null,false],['충무무공훈장',null,false]],awardYear:null,posthumous:false,level:'B',
 where:'강릉 기지, 351고지와 평양 하늘',when:'1951년 10월~1953년',key:'1951-10',
 deeds:'이백세 번 날아올라, 우리 공군 조종사 가운데 가장 많이 출격한 분입니다. 여러 번 실패한 평양 승호리 철교를 낮게 날아 끊었고, 351고지에서 싸우는 병사들을 하늘에서 도왔습니다.',
 fallen:true,died:1965,how:'순직',nation:'KR',honor:'2014-01',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'한국민족문화대백과사전 「승호리철교 차단작전」',url:'https://encykorea.aks.ac.kr/Article/E0032286',opened:true},{name:'매일신문',url:'https://www.imaeil.com/page/view/2020062415061129734',opened:true}]},
{id:'ko-taemun',name:'고태문',rank:'중위 (대위 추서)',unit:'국군 제5사단 제27연대 제9중대장',born:1929,birthLabel:'출생지',hometown:'제주',battles:['hill351'],awardBattle:'hill351',medal:'을지무공훈장',awardYear:null,posthumous:true,level:'A',
 awardText:'351고지에서 전사했고 을지무공훈장이 추서됐습니다.',
 deeds:'중대를 이끌고 동해안의 351고지를 지키던 분입니다.',
 fallen:true,died:null,nation:'KR',honor:'2013-11',basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0004020',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'im-taeksun',name:'임택순',rank:'중위 (대위 추서)',unit:'공군 제10전투비행전대',born:1930,birthLabel:'출생지',hometown:'서울',battles:['hill351'],awardBattle:'hill351',medal:'을지무공훈장',awardYear:1953,posthumous:true,level:'A',
 where:'고성 351고지 하늘',when:'1953년 3월 6일',key:'1953-03',
 deeds:'351고지의 병사들을 도우러 열두 번째로 날아올랐습니다. 날개에 포탄을 맞자 뛰어내리지 않고 포 진지로 기수를 돌렸습니다. 전날 밤 일기에 "사나이 조용히 하늘로 나아간다"고 적었습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2021-03',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=221879',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0047714',opened:true},{name:'국가보훈부 이달의 6·25전쟁영웅',url:'https://mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=221878',opened:false}]},
{id:'kim-hyeonil',name:'김현일',rank:'중위 (대위 추서)',unit:'공군 제10전투비행전대 강릉전진기지',born:1928,birthLabel:'출생지',hometown:'평양',battles:['hill351'],awardBattle:null,medal:'을지무공훈장',awardYear:1953,posthumous:true,level:'B',
 where:'고성 351고지 일대 하늘',when:'1953년 6월 13일',key:'1953-06',
 deeds:'여섯 번째 출격에서 지상군을 돕던 중 대공포에 맞아 전사했습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2026-04',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=271510',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0011047',opened:true},{name:'국가보훈부 보도자료',url:'https://www.korea.kr/briefing/pressReleaseView.do?newsId=155208330',opened:false}]},
{id:'choi-yongdeok',name:'최용덕',rank:'소장',unit:'공군참모총장',born:1898,birthLabel:'출생지',hometown:'서울',battles:['hill351'],awardBattle:null,medal:'태극무공훈장',awardYear:1953,posthumous:false,level:'B',
 where:'고성 351고지 하늘',when:'1952년 12월~1953년 7월',key:'1952-12',
 deeds:'중국에서 비행을 배워 독립을 위해 싸웠고, 해방 뒤 공군을 세웠습니다. 공군참모총장으로 351고지의 병사들을 하늘에서 돕는 작전을 이끌었습니다.',
 fallen:false,died:1969,nation:'KR',honor:'2022-06',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=240907',opened:true}]},
{id:'go-gwangsu',name:'고광수',rank:'중위',unit:'공군 제10전투비행전대 조종사',born:1929,birthLabel:'출생지',hometown:'전남 장성',battles:['hill351'],awardBattle:null,medal:'을지무공훈장',awardYear:1953,posthumous:true,level:'B',
 near:['armistice'],where:'고성 351고지와 중동부 전선',when:'1953년 7월 18일',key:'1953-07',
 deeds:'강릉에서 날아올라 351고지의 우리 병사들을 하늘에서 도왔습니다. 쉰한 번째 출격에서 돌아오지 못해, 이 전쟁에서 전사한 마지막 공군 조종사가 됐습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2025-03',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=263254',opened:true}]},
{id:'kim-geumseong',name:'김금성',rank:'준장',rankNote:'최종 계급',unit:'공군 강릉기지 전투조종사',born:1927,birthLabel:'출생지',hometown:'충북 충주',battles:['hill351'],awardBattle:null,medal:'태극무공훈장',awardYear:1961,posthumous:false,level:'B',
 where:'강릉 기지, 351고지와 평양 하늘',when:'1951년 10월~1953년',key:'1951-10',
 deeds:'F-51 전투기로 백아흔다섯 번 날아올랐습니다. 여덟 번이나 대공포에 맞고도 돌아왔고, 351고지에서 싸우는 병사들을 하늘에서 도왔습니다.',
 fallen:false,died:1961,nation:'KR',honor:'2019-11',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46702',opened:true}]},
// ── 금성 전투
{id:'kim-gyosu',name:'김교수',rank:'대위',unit:'국군 제6사단 제2연대 제6중대장',born:null,birthLabel:'출생지',hometown:null,battles:['geumseong'],awardBattle:'geumseong',medal:'태극무공훈장',awardYear:1953,posthumous:true,level:'A',
 deeds:'교암산에서 포위된 채 중대를 이끌고 여덟 시간 동안 고지를 지키다 전사했습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2015-07',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 보도자료',url:'https://www.korea.kr/briefing/pressReleaseView.do?newsId=156061566',opened:false},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
{id:'yuk-geunsu',name:'육근수',rank:'대령 (준장 추서)',unit:'국군 수도사단 제1기갑연대장',born:1923,birthLabel:'출생지',hometown:'대전',battles:['geumseong'],awardBattle:'geumseong',medal:'을지무공훈장',awardYear:1955,posthumous:true,level:'A',
 where:'강원 금성지구',when:'1953년 7월 14일',key:'1953-07',
 deeds:'위태로워진 제1연대를 구하려고 밤에 대대를 직접 이끌고 나섰습니다. 산 중턱에서 기습을 받자 흩어진 대열을 다시 세우며 맞서다 전사했습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2026-07',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=274030',opened:true},{name:'세계일보',url:'https://www.segye.com/newsView/20260630516987',opened:false}]},
{id:'hong-yunjo',name:'홍윤조',rank:'소위 (중위 추서)',unit:'국군 제8사단 제16연대 통신 가설 장교',born:1927,birthLabel:'출생지',hometown:'평남 평원',battles:['geumseong'],awardBattle:'geumseong',medal:'화랑무공훈장',awardYear:1953,posthumous:true,level:'A',
 where:'금성 전투',when:'1953년 7월 13일',key:'1953-07',
 deeds:'끊어진 전화선 때문에 대대가 철수 명령을 받지 못하자, 대원 열 명과 함께 선을 이으러 나갔습니다. 포탄에 크게 다치고도 "생명선을 연결하라, 부탁한다"는 말을 남겼습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2023-06',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=249519',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0064317',opened:true}]},
{id:'kim-jongmuk',name:'김종묵',rank:'소위',unit:'국군 제6사단 제19연대 제1중대 소대장',born:1928,birthLabel:'출생지',hometown:'황해도 연백',battles:['geumseong'],awardBattle:'geumseong',medal:'을지무공훈장',awardYear:1954,posthumous:true,level:'A',
 deeds:'7월 13일 통신이 끊긴 407고지에서 소대를 이끌고 진지를 지켰습니다. 그때 입은 총상으로 후송 길에 숨졌습니다.',
 fallen:true,died:1953,nation:'KR',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0010488',opened:true}]},
{id:'kim-hanjun',name:'김한준',rank:'대위',unit:'국군 제7사단 제8연대 중대장',born:1929,birthLabel:'출생지',hometown:null,battles:['geumseong'],awardBattle:'geumseong',medal:'태극무공훈장',awardYear:1953,posthumous:false,level:'A',
 near:['armistice'],where:'화천 북쪽 425고지',when:'1953년 7월 13일~',key:'1953-07',
 deeds:'중공군의 마지막 큰 공세 때 중대원들과 425고지를 지켜 냈습니다. 그 고지 뒤에는 화천댐과 부대의 보급로가 있었습니다.',
 fallen:false,died:2012,nation:'KR',honor:'2019-02',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46685',opened:true},{name:'국가보훈부 이달의 6·25전쟁영웅',url:'https://mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=5453',opened:false},{name:'대한민국 정책브리핑',url:'https://www.korea.kr/news/interviewView.do?newsId=148764575',opened:false}]},
// ── 베티고지 전투
{id:'kim-mansul',name:'김만술',rank:'소위',unit:'국군 제1사단 제11연대 제6중대 소대장',born:1931,birthLabel:'출생지',hometown:'경남 함안',battles:['betty'],awardBattle:'betty',medal:'태극무공훈장',medals:['태극무공훈장','미국 십자훈장'],awardYear:null,posthumous:false,level:'A',
 awardText:'이 전투의 공로로 태극무공훈장과 미국 십자훈장을 받았습니다.',
 deeds:'그날 처음 만난 소대원 서른네 명을 이끌고 열세 시간 동안 고지를 지켜 냈습니다.',
 fallen:false,died:1991,nation:'KR',honor:'2012-05',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0009079',opened:true},{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true}]},
// ── 마흔다섯 전투 밖에서
{id:'jang-sepung',name:'장세풍',rank:'대위',unit:'육군포병학교 교도대대 제2포대장',born:1922,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awardYear:1950,posthumous:true,level:'B',
 near:['hangang'],where:'경기 의정부 축석령 아래 자일동',when:'1950년 6월 26일',key:'1950-06',
 deeds:'전차가 50미터 앞에 올 때까지 기다렸다가 곡사포를 곧장 쏘아 맞혔습니다. 뒤따르던 전차의 포격에 포대원들과 함께 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2024-06',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=257183',opened:true}]},
{id:'no-gyeongeok',name:'노경억',rank:'대위',unit:'국군 제17연대 대전차포중대장',born:1926,birthLabel:'출생지',hometown:'평북 철산',battles:[],awardBattle:null,levels:{},medal:'충무무공훈장',awards:[['충무무공훈장',1950,true],['화랑무공훈장',1954,true]],awardYear:1950,posthumous:true,level:'B',
 near:['strait','chuncheon'],where:'옹진반도 강령강',when:'1950년 6월 25일',key:'1950-06',
 deeds:'전쟁 첫날, 대전차포 네 문을 강둑에 놓고 전차 세 대와 장갑차 두 대를 멈춰 세웠습니다. 뒤에 크게 다쳐 11월에 세상을 떠났습니다.',
 fallen:false,died:1950,nation:'KR',honor:'2026-03',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=271007',opened:true}]},
{id:'kim-pungik',name:'김풍익',rank:'소령',unit:'육군포병학교 제2교도대대장',born:null,birthLabel:'출생지',hometown:'충남 예산',battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awards:[['을지무공훈장',1950,true],['충무무공훈장',1950,true]],awardYear:1950,posthumous:true,level:'B',
 near:['chuncheon','hangang'],where:'의정부 금오리',when:'1950년 6월 26일',key:'1950-06',
 deeds:'대포가 전차를 뚫지 못하자 105mm 포를 길가에 세우고 맨눈으로 겨누었습니다. 첫 발로 전차를 멈춰 세웠고, 두 번째 포탄을 넣던 순간 부하들과 함께 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2012-06',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://www.mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0010907',opened:true}]},
{id:'kim-gitae',name:'김기태',rank:'경위',unit:'경기 장단경찰서 고랑포지서',born:1918,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 near:['hangang'],where:'파주 고랑포',when:'1950년 6월 25일',key:'1950-06',
 deeds:'전쟁 첫날 지서를 빼앗기자 스물한 명의 특공대를 이끌고 되찾으러 나섰습니다. 전차의 포탄에 맞아 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2023-10',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=252541',opened:true}]},
{id:'kim-jaeok',name:'김재옥',rank:'',unit:'충주 동락초등학교 교사',born:1931,birthLabel:'출생지',hometown:'충북 음성',battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 near:['jukmiryeong'],where:'충주 동락리',when:'1950년 7월 7일',key:'1950-07',
 deeds:'교사가 된 지 한 달도 되지 않았을 때, 학교에 들어온 북한군의 움직임을 산 너머 국군에게 달려가 알렸습니다. 제6사단 제7연대가 그 부대를 기습해 막아 냈습니다.',
 fallen:false,died:1963,nation:'KR',honor:'2013-08',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'한국민족문화대백과사전 「동락리전투」',url:'https://encykorea.aks.ac.kr/Article/E0016358',opened:true},{name:'위키백과 「김재옥」',url:'https://ko.wikipedia.org/wiki/%EA%B9%80%EC%9E%AC%EC%98%A5',opened:true}]},
{id:'robert-martin',name:'로버트 R. 마틴',nameOrig:'Robert R. Martin',rank:'대령',unit:'미국 육군 제24사단 제34연대장',born:1902,birthLabel:'출생지',hometown:'미국 오하이오주 털리도',battles:[],awardBattle:null,levels:{},medal:'미국 수훈십자훈장',awardYear:1950,posthumous:true,level:'B',
 near:['jukmiryeong'],where:'충남 천안',when:'1950년 7월 8일',key:'1950-07',
 deeds:'연대를 맡은 이튿날 아침, 천안 시내로 들어온 전차 앞에 로켓포를 들고 직접 나섰다가 쓰러졌습니다. 천안에는 그의 이름을 딴 공원이 있습니다.',
 fallen:true,died:1950,nation:'US',honor:'2013-10',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'영어 위키백과(미국 수훈십자훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Robert_R._Martin',opened:true}]},
{id:'lee-ilyeong',name:'이일영',rank:'중위',unit:'공군 전투조종사',born:1928,birthLabel:'출생지',hometown:'경북 안동',battles:[],awardBattle:null,levels:{},medal:'충무무공훈장',awards:[['충무무공훈장',1951,false],['충무무공훈장',1952,true]],awardYear:1951,posthumous:false,level:'B',
 near:['dabudong','nakdong'],where:'낙동강과 동부전선 하늘',when:'1950년 여름 ~ 1952년 1월 9일',key:'1950-07',
 deeds:'마흔네 번 날아올라 낙동강 방어선을 돕고 보급로를 끊었습니다. 1952년 1월 원산 근처에서 임무를 마치고 돌아오다 적 진지를 보고 다시 내려갔고, 돌아오지 못했습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2026-01',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=269702',opened:true}]},
{id:'nam-jepyeong',name:'남제평',rank:'경위',unit:'곡성경찰서 정보참모',born:1918,birthLabel:'출생지',hometown:'충북 음성',battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 near:['haman'],where:'전남 곡성 압록교와 태안사',when:'1950년 7월 29일~8월 6일',key:'1950-07',
 deeds:'경찰관들과 압록교에 숨어 있다가 북한군 대열을 막아 세웠고, 여드레 뒤 태안사에서 마흔일곱 명의 동료와 함께 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2024-10',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=260253',opened:true}]},
{id:'lee-geunseok',name:'이근석',rank:'대령',unit:'공군 비행단장',born:null,birthLabel:'출생지',hometown:'평남 평원',battles:[],awardBattle:null,levels:{},medal:'태극무공훈장',awardYear:null,posthumous:true,level:'B',
 near:['hangang','jukmiryeong'],where:'경기 안양 하늘',when:'1950년 7월',key:'1950-07',
 deeds:'새로 받은 전투기를 이끌고 한강을 넘어오는 전차를 막으러 날아올랐다가 돌아오지 못했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2011-07',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://www.mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0043817',opened:true}]},
{id:'hyeon-sihak',name:'현시학',rank:'소장',rankNote:'최종 계급',unit:'해군 삼각산함(PC-703) 부장, 뒤에 지리산함(PC-704) 함장',born:1924,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awardYear:1952,posthumous:false,level:'B',
 near:['retreat14'],where:'통영 앞바다와 황해도 월사리',when:'1950년 7월~1951년 1월',key:'1950-07',
 deeds:'배로 통영상륙작전을 도왔습니다. 1951년 1월에는 황해도 바닷가에 갇힌 피란민 5천여 명을 배에 태워 백령도로 옮겼습니다.',
 fallen:false,died:1989,nation:'KR',honor:'2018-03',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46663',opened:true}]},
{id:'lee-junsik',name:'이준식',rank:'준장',unit:'국군 제3사단장',born:1900,birthLabel:'출생지',hometown:'평남 순천',battles:[],awardBattle:null,levels:{},medal:'태극무공훈장',awardYear:1954,posthumous:false,level:'B',
 near:['pohang'],where:'영덕·영해',when:'1950년 7월 14일~8월 2일',key:'1950-07',
 deeds:'광복군으로 싸웠던 독립운동가입니다. 전쟁이 나자 제3사단을 이끌고 영덕에서 북한군을 붙들어, 포항으로 내려오는 길을 막았습니다.',
 fallen:false,died:1966,nation:'KR',honor:'2025-04',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=263843',opened:true}]},
{id:'kim-haesu',name:'김해수',rank:'경감',unit:'전투경찰 제8대대 제1중대장',born:1924,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 where:'영월 녹전리 송현고개',when:'1950년 7월 8일',key:'1950-07',
 deeds:'마흔일곱 명의 결사대를 이끌고 영월로 다시 들어가다 큰 부대와 마주쳤습니다. 앞에서 지휘하다 전사했고, 그 싸움이 남쪽으로 내려오는 걸음을 늦추었습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2018-07',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46672',opened:true}]},
{id:'seok-sangik',name:'석상익',rank:'경위',unit:'전투경찰 제8대대',born:1917,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 where:'영월 녹전리 송현고개',when:'1950년 7월 8일',key:'1950-07',
 deeds:'김해수 경감이 쓰러지자 결사대를 이어받아 지휘하다 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2018-07',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46672',opened:true}]},
{id:'han-munsik',name:'한문식',rank:'소령',unit:'해군 김해정(YMS-505) 정장, 금강산함(PC-702) 함장',born:1927,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'충무무공훈장',awards:[['충무무공훈장',1951,false],['을지무공훈장',1952,false],['충무무공훈장',1953,false]],awardYear:1951,posthumous:false,level:'B',
 near:['strait'],where:'서해, 황해도 옹진 창린도',when:'1950년 8월, 1952년 7월',key:'1950-08',
 deeds:'서해의 섬 창린도를 되찾을 때, 우리 편을 알아보도록 흰 천을 한 장씩 지니게 하자고 했습니다. 유격대 140여 명을 새벽 바다로 데려다주었습니다.',
 fallen:false,died:1995,nation:'KR',honor:'2024-03',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=255340',opened:true}]},
{id:'heo-bongik',name:'허봉익',rank:'대위',unit:'국군 제8사단 제16연대 중대장',born:1926,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'태극무공훈장',awardYear:1954,posthumous:true,level:'B',
 near:['dabudong'],where:'안동',when:'1950년 8월 2일',key:'1950-08',
 deeds:'철수 명령이 늦게 닿아 부대가 둘러싸였습니다. 두 소대를 이끌고 안동으로 들어오는 적과 백병전을 벌이다 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2018-08',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46673',opened:true}]},
{id:'jeon-guseo',name:'전구서',rank:'일등상사',unit:'정찰비행부대 (육군 제2군단 지원)',born:null,birthLabel:'출생지',hometown:'평남 강동',battles:[],awardBattle:null,levels:{},medal:'충무무공훈장',awardYear:null,posthumous:true,level:'B',
 near:['angang','hyeongsan'],where:'영천',when:'1950년 9월 5일~6일',key:'1950-09',
 deeds:'포화를 무릅쓰고 영천중학교 운동장에 내려 적의 움직임을 살피고 알렸습니다. 영천을 되찾는 데 큰 힘이 됐습니다. 한 달 뒤 화천 하늘에서 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2015-10',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://www.mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0049258',opened:true}]},
{id:'melvin-brown',name:'멜빈 L. 브라운',nameOrig:'Melvin L. Brown',rank:'일병',unit:'미국 제1기병사단 제8공병대대 D중대',born:1931,birthLabel:'출생지',hometown:'미국 펜실베이니아주 머해피',battles:[],awardBattle:null,levels:{},medal:'미국 명예훈장',awardYear:1951,posthumous:true,level:'B',
 near:['dabudong'],where:'칠곡 가산산성 755고지',when:'1950년 9월 4일',key:'1950-09',
 deeds:'높은 성벽 위에 홀로 서서, 탄약이 떨어진 뒤에도 자리를 지켰습니다. 그 모습을 본 소대가 힘을 내 산성을 지켜 냈습니다.',
 fallen:true,died:1950,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Melvin_L._Brown',opened:true}]},
{id:'kenneth-muir',name:'케네스 뮤어',nameOrig:'Kenneth Muir',rank:'소령',unit:'영국 아길 앤드 서덜랜드 하이랜더스 연대 부대대장',born:1912,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'영국 빅토리아 십자훈장',awardYear:null,posthumous:true,level:'B',
 where:'성주 신부리 282고지',when:'1950년 9월 23일',key:'1950-09',
 deeds:'위기에 빠진 두 중대를 스스로 맡아 이끌고 고지에 올랐습니다. 다시 밀려오는 적 앞에서 직접 기관총을 잡고 전우들을 구하다 전사했습니다.',
 fallen:true,died:1950,nation:'GB',honor:'2019-03',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46688',opened:true}]},
{id:'kim-hyeonsuk',name:'김현숙',rank:'대령',rankNote:'최종 계급',unit:'여자의용군교육대 초대 교육대장',born:1915,birthLabel:'출생지',hometown:'평양',battles:[],awardBattle:null,levels:{},medal:'미국 공로훈장',awardYear:1954,posthumous:false,level:'B',
 where:'부산 여자의용군교육대',when:'1950년 9월~',key:'1950-09',
 deeds:'여자도 나라를 지키겠다며 여자의용군을 모으자고 건의했습니다. 첫 교육대장으로 874명을 가르쳐 전선과 후방으로 보냈습니다.',
 fallen:false,died:1981,nation:'KR',honor:'2018-05',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46667',opened:true}]},
{id:'park-yanggyu',name:'박양규',rank:'순경',unit:'전남 나주경찰서',born:1924,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 where:'나주 교동 나주중학교',when:'1950년 9월 10일',key:'1950-09',
 deeds:'나주를 지키려고 학교에 숨어 적을 살피다 홀로 맞섰습니다. 끝까지 물러서지 않고 싸우다 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2020-10',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46725',opened:true}]},
{id:'kim-jaebong',name:'김재봉',rank:'경사',unit:'전남경찰국 장흥경찰서',born:1922,birthLabel:'출생지',hometown:'전남',battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 where:'완도 약산도 앞바다',when:'1950년 9월 14일',key:'1950-09',
 deeds:'어둠을 타고 바다를 건너온 큰 부대에 맞서 동료 경찰들과 열여섯 시간을 싸우다 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2022-10',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=243976',opened:true}]},
{id:'lee-changhwan',name:'이창환',rank:'하사',unit:'해병대 제1연대 제3대대 제11중대 제2분대장',born:1929,birthLabel:'출생지',hometown:'경북 경산',battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 near:['kunuri'],where:'평안남도 양덕군 동양리',when:'1950년 11월 20일',key:'1950-11',
 deeds:'평양과 원산을 잇는 길목을 지키러 분대를 이끌고 맨 앞에 섰습니다. 갑작스러운 공격 속으로 뛰어들어 싸우다 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2022-11',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=244396',opened:true}]},
{id:'han-gyutaek',name:'한규택',rank:'하사',unit:'해병대 제1연대 제3대대 제11중대 기관총 사수',born:1930,birthLabel:'출생지',hometown:'제주',battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 near:['kunuri'],where:'평안남도 양덕군 동양리',when:'1950년 11월 20일',key:'1950-11',
 deeds:'제주에서 스스로 입대했습니다. 이미 다친 몸으로 기관총을 놓지 않고, 중대가 빠져나갈 때까지 엄호하다 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2022-11',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=244396',opened:true}]},
{id:'jo-gwanmuk',name:'조관묵',rank:'경위',unit:'춘천경찰서 양구파견대 중대장',born:1927,birthLabel:'출생지',hometown:'강원 양구',battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 where:'양구와 춘천 사이 내평리',when:'1950년 11월 3일',key:'1950-11',
 deeds:'대원 서른여 명과 양구를 지켰습니다. 시민 이천여 명이 뒤로 물러날 때까지 싸우다 전사했습니다.',
 fallen:true,died:1950,nation:'KR',honor:'2019-05',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46692',opened:true}]},
{id:'van-fleet',name:'제임스 A. 밴 플리트',nameOrig:'James A. Van Fleet',rank:'중장',unit:'미국 제8군 사령관',born:1892,birthLabel:'출생지',hometown:'미국 뉴저지주',battles:[],awardBattle:null,levels:{},medal:'미국 수훈십자훈장',awardYear:1953,posthumous:false,level:'B',
 where:'한국 전선',when:'1951년 4월~1953년 2월',key:'1951-04',
 deeds:'물러나자는 참모의 말을 듣지 않고 전선을 다시 북쪽으로 밀어 올렸습니다. 전쟁 중에 육군사관학교가 다시 문을 열도록 도왔습니다.',
 fallen:false,died:1992,nation:'US',honor:'2026-06',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=272870',opened:true}]},
{id:'erdonmez',name:'무자페르 에르된메즈',nameOrig:'Muzaffer Erdönmez',rank:'중위',unit:'튀르키예 공군 (미국 제452폭격비행단 제729폭격대대)',born:1922,birthLabel:'출생지',hometown:'튀르키예 이스탄불',battles:[],awardBattle:null,levels:{},medal:'미국 항공훈장',awardYear:1951,posthumous:true,level:'B',
 where:'평안남도 순천 하늘',when:'1951년 4월 21일',key:'1951-04',
 deeds:'땅에서 비행기를 이끄는 임무로 왔다가 조종사로 날게 해 달라고 했습니다. 석 달 동안 스물다섯 번 날아올랐고, 다리를 끊는 임무에서 돌아오지 못했습니다.',
 fallen:true,died:1951,nation:'TR',honor:'2022-04',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=239522',opened:true}]},
{id:'hiroshi-miyamura',name:'히로시 H. 미야무라',nameOrig:'Hiroshi H. Miyamura',rank:'상병',unit:'미국 제3사단 제7연대 제2대대 H중대',born:1925,birthLabel:'출생지',hometown:'미국 뉴멕시코주 갤럽',battles:[],awardBattle:null,levels:{},medal:'미국 명예훈장',awardYear:1953,posthumous:false,level:'B',
 near:['seolmari'],where:'연천 대전리 부근',when:'1951년 4월 24일~25일',key:'1951-04',
 deeds:'중대가 물러나는 동안 기관총을 잡고 홀로 남았다가 포로가 되었습니다. 훈장이 정해졌다는 소식은 그가 살아 돌아올 때까지 비밀에 부쳐졌습니다.',
 fallen:false,died:2022,nation:'US',honor:null,basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Hiroshi_H._Miyamura',opened:true}]},
{id:'kim-youngok',name:'김영옥',nameOrig:'Young-Oak Kim',rank:'대위',unit:'미국 제7사단 제31연대 정보참모, 뒤에 제1대대장',born:1919,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'태극무공훈장',awards:[['태극무공훈장',2005,false],['미국 은성무공훈장',null,false]],awardYear:2005,posthumous:false,level:'B',
 near:['yongmunsan'],where:'구만산·탑골과 춘천 금병산',when:'1951년 5월',key:'1951-05',
 deeds:'미국에서 태어난 한국인입니다. 전쟁 소식을 듣고 스스로 군복을 다시 입었습니다. 지친 부대를 직접 이끌고 가장 먼저 캔자스 선에 닿았습니다.',
 fallen:false,died:2005,nation:'US',honor:'2019-01',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46684',opened:true}]},
{id:'park-pyeonggil',name:'박평길',rank:'병장',unit:'국군 제11사단 제13연대 제9중대 분대장',born:1925,birthLabel:'출생지',hometown:'제주',battles:[],awardBattle:null,levels:{},medal:'화랑무공훈장',awardYear:1951,posthumous:true,level:'B',
 near:['dosolsan'],where:'고성 수동면 564고지',when:'1951년 6월 18일',key:'1951-06',
 deeds:'아내와 아이들을 두고 스스로 입대했습니다. 총에 맞은 다리로 진지까지 달려가 수류탄을 던져 전우들의 길을 열고 전사했습니다.',
 fallen:true,died:1951,nation:'KR',honor:'2020-01',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46706',opened:true}]},
{id:'kim-yeongguk',name:'김영국',rank:'중위',unit:'국군 제2사단 제32연대 제7중대장',born:1928,birthLabel:'출생지',hometown:'충북 진천',battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awards:[['을지무공훈장',1951,true],['화랑무공훈장',1951,false]],awardYear:1951,posthumous:true,level:'B',
 near:['bongdang'],where:'김화 734고지',when:'1951년 9월 1일~2일',key:'1951-09',
 deeds:'대대 규모의 공격에 맞서 중대원들과 734고지를 지켰습니다. 맨 앞에서 싸우다 전사했고, 남은 이들이 곳곳에서 버텨 며칠 뒤 고지를 되찾았습니다.',
 fallen:true,died:1951,nation:'KR',honor:'2020-02',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46709',opened:true}]},
{id:'speakman',name:'윌리엄 스피크먼',nameOrig:'William Speakman',rank:'이병',unit:'영국 왕립 스코틀랜드 국경연대 제1대대',born:1927,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'태극무공훈장',awards:[['영국 빅토리아 십자훈장',1952,false],['태극무공훈장',2015,false]],awardYear:2015,posthumous:false,level:'B',
 where:'연천 마량산',when:'1951년 11월 4일',key:'1951-11',
 deeds:'전우 여섯 명을 모아 달려 나가 중대가 물러날 시간을 벌었습니다. 다쳐서 돌아갔다가 석 달 뒤 스스로 다시 왔습니다. "내가 지켜낸 한국 땅에 묻히고 싶다"는 뜻대로 부산 유엔기념공원에 잠들어 있습니다.',
 fallen:false,died:2018,nation:'GB',honor:'2021-02',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=220456',opened:true}]},
{id:'do-taecheol',name:'도태철',rank:'소위',unit:'국군 제6사단 제7연대 소대장',born:1928,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awardYear:1952,posthumous:true,level:'B',
 near:['christmas'],where:'김화 북한강가 949고지',when:'1951년 11월 17일',key:'1951-11',
 deeds:'대원 다섯과 새벽 강을 건너 적의 자리를 지도에 그렸습니다. 지도를 대원들 손에 들려 보내고 홀로 더 들어갔다가 돌아오지 못했습니다. 부대는 그 지도로 강을 건넜습니다.',
 fallen:true,died:1951,nation:'KR',honor:'2025-05',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=264570',opened:true}]},
{id:'min-hyedong',name:'민혜동',rank:'소위',unit:'국군 제9사단 제29연대 제11중대 소대장',born:1918,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'화랑무공훈장',awards:[['화랑무공훈장',1951,false],['충무무공훈장',1951,true]],awardYear:1951,posthumous:false,level:'B',
 where:'철원 281고지',when:'1951년 11월 4일',key:'1951-11',
 deeds:'빼앗긴 281고지를 되찾으러 나선 날, 기관총이 길을 막자 수류탄을 들고 다가갔습니다. 대원들이 그 길로 고지를 되찾았습니다.',
 fallen:true,died:1951,nation:'KR',honor:'2023-09',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=251693',opened:true}]},
{id:'choi-jaehyo',name:'최재효',rank:'하사',unit:'국군 제9사단 제29연대 제9중대',born:1933,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'충무무공훈장',awardYear:1951,posthumous:false,level:'B',
 where:'철원 281고지',when:'1951년 11월 4일',key:'1951-11',
 deeds:'전날 빼앗긴 고지를 되찾으러 특공대에 자원했습니다. 전우와 먼저 절벽을 기어올라 기관총 진지 두 곳을 멈추었고, 그날 낮 고지를 되찾았습니다.',
 fallen:false,died:1983,nation:'KR',honor:'2018-11',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46680',opened:true}]},
{id:'an-byeongseop',name:'안병섭',rank:'일등중사',unit:'국군 제1사단 제15연대',born:1924,birthLabel:'출생지',hometown:'경기 파주',battles:[],awardBattle:null,levels:{},medal:'충무무공훈장',awardYear:1952,posthumous:false,level:'B',
 where:'경기 연천 임진강 북쪽 두매리 고지',when:'1952년 1월',key:'1952-01',
 deeds:'네 사람으로 특공조를 짜 기관총 진지에 수류탄을 던져 고지를 되찾는 길을 열었습니다. 그해 11월 밤 수색에 나섰다가 전사했습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2025-01',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=261769',opened:true}]},
{id:'park-duwon',name:'박두원',rank:'중위',unit:'공군 제10전투비행전대, 재일학도의용군',born:1926,birthLabel:'출생지',hometown:'경북 경주',battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awardYear:1952,posthumous:true,level:'B',
 near:['hill351'],where:'황해도 송림과 동해안의 하늘',when:'1952년 2월~8월',key:'1952-02',
 deeds:'일본에서 공부하다 전쟁 소식을 듣고 돌아와 조종사가 되었습니다. 여든아홉 번째로 날아오른 날 바다에서 돌아오지 못했습니다.',
 fallen:true,died:1952,how:'순직',nation:'KR',honor:'2024-08',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=258740',opened:true}]},
{id:'george-davis',name:'조지 A. 데이비스 주니어',nameOrig:'George A. Davis Jr.',rank:'소령',rankNote:'중령 추서',unit:'미국 공군 제4전투요격비행단',born:1920,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'미국 명예훈장',awardYear:1954,posthumous:true,level:'B',
 where:'압록강 남쪽 하늘',when:'1952년 2월 10일',key:'1952-02',
 deeds:'위험에 놓인 동료 비행기를 구하려고 더 많은 적기 사이로 뛰어들었다가 돌아오지 못했습니다. 예순 번 날아올랐습니다.',
 fallen:true,died:1952,nation:'US',honor:'2024-02',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=254713',opened:true}]},
{id:'seo-hongseon',name:'서홍선',rank:'소위',unit:'국군 제3사단 수색중대',born:1930,birthLabel:'출생지',hometown:'전남 담양',battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 near:['heartbreak','christmas'],where:'양구 북쪽 662고지',when:'1952년 2월 15일',key:'1952-02',
 deeds:'기관총 사수가 쓰러지자 직접 기관총을 잡고 마지막까지 자리를 지켰습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2026-02',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=270358',opened:true}]},
{id:'van-fleet-jr',name:'제임스 A. 밴 플리트 2세',nameOrig:'James A. Van Fleet Jr.',rank:'대위',unit:'미국 공군 B-26 조종사',born:1925,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 where:'서해 해주 근처 하늘',when:'1952년 4월 4일',key:'1952-04',
 deeds:'아버지가 사령관으로 있던 전쟁에 스스로 자원한 조종사입니다. 스물일곱 살이던 봄밤, 폭격 임무에서 돌아오지 못했습니다.',
 fallen:true,died:1952,how:'실종',nation:'US',honor:'2026-06',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=272870',opened:true}]},
{id:'choi-byeongik',name:'최병익',rank:'소위',unit:'국군 제8사단 제10연대 제3중대 소대장',born:1930,birthLabel:'출생지',hometown:'충북 청주',battles:[],awardBattle:null,levels:{},medal:'충무무공훈장',awardYear:1952,posthumous:true,level:'B',
 near:['sudo'],where:'강원 인제 서화면 705고지',when:'1952년 9월',key:'1952-09',
 deeds:'위기에 빠진 분대로 달려가 "소대장이 여기 왔다"고 외치며 함께 싸우다 전사했습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2024-09',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=259356',opened:true}]},
{id:'seong-gwansik',name:'성관식',rank:'소위',unit:'해병대 제1연대 제3대대 제2소대장',born:1928,birthLabel:'출생지',hometown:'광주',battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awardYear:1958,posthumous:true,level:'B',
 where:'장단 사천강 36전진진지',when:'1952년 9월',key:'1952-09',
 deeds:'무너진 참호에 대원 다섯 명과 함께 묻혔습니다. 흙 속에서 무전기를 찾아내 포를 불러 진지를 지켰습니다.',
 fallen:true,died:1958,how:'순직',nation:'KR',honor:'2020-04',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46713',opened:true}]},
{id:'lee-jaeguk',name:'이재국',rank:'소령',rankNote:'최종 계급',unit:'공군 제10전투비행전대 조종사',born:1932,birthLabel:'출생지',hometown:'평북 신의주',battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awardYear:1953,posthumous:false,level:'B',
 near:['hill351'],where:'강릉 기지와 고성 하늘',when:'1952년 9월~1953년 3월',key:'1952-09',
 deeds:'일곱 달 동안 아흔아홉 번 날아올랐습니다. 불붙은 비행기를 몰고 살아 돌아왔고, 다친 몸을 추슬러 다시 조종간을 잡았습니다.',
 fallen:true,died:1955,how:'순직',nation:'KR',honor:'2020-03',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46710',opened:true}]},
{id:'han-juseop',name:'한주섭',rank:'소위',unit:'해병 제1연대',born:1932,birthLabel:'출생지',hometown:'서울',battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awardYear:1953,posthumous:false,level:'B',
 where:'파주 장단·사천강 37전초진지',when:'1952년 10월',key:'1952-10',
 deeds:'빼앗긴 전초진지를 되찾으러 부대원들과 달려 올라가, 몸으로 맞붙는 싸움 끝에 진지를 지켜 냈습니다.',
 fallen:false,died:1987,nation:'KR',honor:'2025-10',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=268309',opened:true}]},
{id:'choi-jongseong',name:'최종성',rank:'소위',unit:'공군 제10전투비행전대',born:1931,birthLabel:'출생지',hometown:'경남 거창',battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awardYear:1952,posthumous:false,level:'B',
 near:['jeogyeok','hill351'],where:'고성과 원산 하늘',when:'1952년 10월~11월 2일',key:'1952-10',
 deeds:'조종사가 된 지 석 달, 하루에 두 번씩 날아올라 동부전선의 보급로를 끊었습니다. 11월 2일 안변으로 떠난 출격에서 돌아오지 못했습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2023-02',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=246640',opened:true}]},
{id:'kim-wangho',name:'김왕호',rank:'대위',unit:'국군 제3사단 제22연대 제1대대 제3중대장',born:1929,birthLabel:'출생지',hometown:'평남 안주',battles:[],awardBattle:null,levels:{},medal:'화랑무공훈장',awards:[['화랑무공훈장',1952,false],['충무무공훈장',1953,false]],awardYear:1952,posthumous:false,level:'B',
 near:['christmas','jeogyeok'],where:'인제 서화 북쪽 748고지',when:'1952년 10월 2일',key:'1952-10',
 deeds:'정면으로는 어렵다고 보고, 포격 없이 밤을 틈타 진지 뒤로 돌아 들어갔습니다. 빼앗겼던 748고지를 되찾는 길을 열었습니다. 이듬해 6월 김화에서 전사했습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2022-08',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=242228',opened:true}]},
{id:'song-taeho',name:'송태호',rank:'하사',unit:'국군 제1사단 제15연대 수색중대 소총수',born:1930,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'화랑무공훈장',awardYear:1952,posthumous:false,level:'B',
 near:['baekma','betty'],where:'연천 북쪽 임진강가 니키고지',when:'1952년 10월 6일',key:'1952-10',
 deeds:'동굴 진지가 에워싸이자 네 사람이 결사대로 나섰습니다. 무너진 흙더미를 대검으로 파고 나와 신호탄을 올렸고, 달려온 전우들과 고지를 지켰습니다. 정전을 한 달 앞두고 전사했습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2022-05',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=240225',opened:true}]},
{id:'kim-yongho',name:'김용호',rank:'소위',unit:'해병대 제1연대 제11중대 제3소대장',born:1929,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'충무무공훈장',awardYear:1953,posthumous:true,level:'B',
 where:'장단 사천강 전초진지',when:'1952년 10월 31일',key:'1952-10',
 deeds:'한 소대로 대대를 막았습니다. 진지가 뚫리자 자기 자리에 포를 쏘아 달라고 했고, 진지는 지켜졌습니다. 이튿날 부하들이 잠든 고지에서 세상을 떠났습니다.',
 fallen:false,died:1952,nation:'KR',honor:'2021-04',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=222952',opened:true}]},
{id:'kim-gaptae',name:'김갑태',rank:'대위',unit:'국군 제3사단 제22연대 제1중대장, 대대장 대리',born:1924,birthLabel:'출생지',hometown:'부산',battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awardYear:1953,posthumous:true,level:'B',
 where:'인제 서화 북쪽 748고지',when:'1952년 10월 2일',key:'1952-10',
 deeds:'빼앗긴 고지를 되찾으러 맨 앞에서 올랐습니다. 포탄 파편에 쓰러지자 부대원들이 더 힘껏 올라 고지를 되찾았습니다. 사흘 뒤 눈을 감았습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2021-01',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=219759',opened:true}]},
{id:'lee-jungyu',name:'이준규',rank:'경사',unit:'강원 경찰',born:null,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 where:'강원 강릉',when:'1952년 12월 15일',key:'1952-12',
 deeds:'새벽 산길에서 가장 먼저 달려나가 동료들을 지켰습니다.',
 fallen:true,died:1952,nation:'KR',honor:'2025-12',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=269196',opened:true}]},
{id:'ted-williams',name:'테드 윌리엄스',nameOrig:'Ted Williams',rank:'대위',unit:'미국 해병 제311전투비행대대 조종사',born:1918,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 where:'포항 기지와 평양 남쪽 하늘',when:'1953년 2월~8월',key:'1953-02',
 deeds:'야구 역사에 남은 강타자입니다. 방망이를 내려놓고 조종사로 와 서른아홉 번 날아올랐습니다. 대공포에 맞은 비행기를 몰고 돌아온 날도 있었습니다.',
 fallen:false,died:2002,nation:'US',honor:'2023-07',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=250511',opened:true}]},
{id:'daniel-matthews',name:'대니얼 P. 매슈스',nameOrig:'Daniel P. Matthews',rank:'병장',unit:'미국 해병 제1사단 제7연대 제2대대 F중대',born:1931,birthLabel:'출생지',hometown:'미국 캘리포니아주 밴나이스',battles:[],awardBattle:null,levels:{},medal:'미국 명예훈장',awardYear:1954,posthumous:true,level:'B',
 near:['nevada'],where:'판문점 부근 베가스 전초',when:'1953년 3월 28일',key:'1953-03',
 deeds:'다친 전우를 옮기지 못하게 막던 기관총을 향해 혼자 뛰어올랐습니다. 기관총이 멈춘 사이 전우는 안전한 곳으로 옮겨졌습니다.',
 fallen:true,died:1953,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Daniel_P._Matthews',opened:true}]},
{id:'kim-yeongdeok',name:'김영덕',rank:'하사',unit:'국군 제8사단 제16연대 제11중대',born:1928,birthLabel:'출생지',hometown:'경남 밀양',battles:[],awardBattle:null,levels:{},medal:'화랑무공훈장',awardYear:1954,posthumous:true,level:'B',
 near:['sudo'],where:'수도고지·지형능선',when:'1953년 5월 30일',key:'1953-05',
 deeds:'다리에 총을 맞고도 기어서 기관총 진지까지 다가갔습니다. 총구멍으로 수류탄을 밀어 넣어 진지를 부수고 함께 전사했습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2026-05',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=272201',opened:true}]},
{id:'kim-ungsu',name:'김웅수',rank:'준장',unit:'국군 제2사단장',born:1923,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'태극무공훈장',awardYear:1954,posthumous:false,level:'B',
 near:['betty','geumseong'],where:'강원 철원 화살머리고지(281고지)',when:'1953년 6월 29일~7월 11일',key:'1953-06',
 deeds:'정면과 뒤쪽을 한밤에 함께 치는 방법으로, 빼앗긴 전초진지를 되찾고 고지를 지켜 냈습니다.',
 fallen:false,died:2018,nation:'KR',honor:'2024-07',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=258128',opened:true}]},
{id:'kim-gwangsu',name:'김광수',rank:'중위',unit:'국군 제9사단 제30연대 제11중대 선임장교',born:1931,birthLabel:'출생지',hometown:'평북 정주',battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awardYear:1953,posthumous:true,level:'B',
 near:['harry','geumseong'],where:'강원 김화 북진능선 K고지',when:'1953년 6월',key:'1953-06',
 deeds:'중대의 진지를 빼앗기자 남은 부대원들과 다시 올라가 K고지를 되찾았습니다. 수류탄에 크게 다친 뒤에도 자리를 지키다 전사했습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2026-06',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=272870',opened:true}]},
{id:'yeo-bango',name:'여방오',rank:'일등중사',unit:'국군 제12사단 제52연대 제9중대 분대장',born:null,birthLabel:'출생지',hometown:null,battles:[],awardBattle:null,levels:{},medal:'을지무공훈장',awardYear:1955,posthumous:true,level:'B',
 near:['hill351','geumseong'],where:'인제 854고지',when:'1953년 6월 9일',key:'1953-06',
 deeds:'비행기가 알아볼 표지판을 등에 메고 맨 앞에 섰습니다. 우리 비행기를 숨은 기관총 진지로 이끌어 고지로 가는 길을 열고 전사했습니다.',
 fallen:true,died:1953,nation:'KR',honor:'2013-01',basis:'전사',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 목록',url:'https://www.mpva.go.kr/mpva/contents.do?key=2134',opened:true},{name:'한국민족문화대백과사전',url:'https://encykorea.aks.ac.kr/Article/E0036346',opened:true}]},
{id:'ambrosio-guillen',name:'암브로시오 기옌',nameOrig:'Ambrosio Guillen',rank:'하사',unit:'미국 해병 제1사단 제7연대 제2대대 F중대',born:1929,birthLabel:'출생지',hometown:'미국 콜로라도주 라훈타',battles:[],awardBattle:null,levels:{},medal:'미국 명예훈장',awardYear:1954,posthumous:true,level:'B',
 near:['armistice'],where:'판문점 부근 전초',when:'1953년 7월 25일',key:'1953-07',
 deeds:'정전을 이틀 앞둔 밤이었습니다. 포탄 속을 오가며 소대원들을 지키고 다친 이들을 먼저 내려보냈습니다. 자신의 치료는 끝까지 미루었습니다.',
 fallen:true,died:1953,nation:'US',honor:null,basis:'전사',checked:'2026-12-28',source:[{name:'영어 위키백과(미국 명예훈장 표창문 수록)',url:'https://en.wikipedia.org/wiki/Ambrosio_Guillen',opened:true}]},
{id:'hong-eunhye',name:'홍은혜',rank:'',unit:'해군 가족',born:1917,birthLabel:'출생지',hometown:'경남 마산',battles:[],awardBattle:null,levels:{},medal:'',awardYear:null,posthumous:false,level:'C',
 when:'전쟁 앞뒤',key:'9999',
 deeds:'해군 가족들과 삯바느질로 돈을 모아 첫 전투함 백두산함을 들여오는 데 힘을 보탰습니다. 전쟁 동안에는 다친 해군과 해병을 돌보았습니다.',
 fallen:false,died:2017,nation:'KR',honor:'2019-08',basis:'국가 공식 소개',checked:'2026-12-28',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46697',opened:true}]},
];
/* </HEROES> */

// 한 쪽에 함께 모시는 분들
export const TOGETHER={
 munsanho:{official:'munsan-ho',honor:'2022-09',title:'문산호의 사람들',unit:'교통부 대한해운공사 소속 상륙함 문산호',
  deeds:'학도병을 태우고 장사 앞바다로 나아간 배의 선장과 선원입니다. 높은 파도에 배가 좌초한 뒤 모두 전사했습니다.',
  award:'선장에게는 2018년 충무무공훈장이, 선원 열 분에게는 2019년 화랑무공훈장이 추서됐습니다. 군인이 아니라는 이유로 예순여덟 해 넘게 빠져 있던 이름입니다.'},
};

// 이름이 남지 않은 분들. 영웅과 같은 크기의 카드로 보여 준다.
const S_STU=enc('E0060801');
export const GROUPS=[
{id:'pc701',name:'백두산함 승조원',sub:'해군 첫 전투함을 타고 나간 사람들',battles:['strait'],lead:'배에 탄 모두가 함께 기려지는 이름입니다',
 text:'해군 장병과 가족들이 모은 성금에 정부 지원금을 보태 들여온 우리나라 첫 전투함입니다. 전쟁 첫날 밤, 그 배로 나아가 부산으로 향하던 무장 수송선을 막아 냈습니다.',
 medal:'2021년 6월 백두산함이 이달의 6·25전쟁영웅으로 뽑혔습니다. 한 분 한 분의 훈장 기록은 모으고 있습니다.',
 source:[official(224433),news('아주경제','https://www.ajunews.com/view/20210531090942197')]},
{id:'citizen',name:'춘천의 시민과 학생',sub:'포탄을 나른 사람들',battles:['chuncheon'],
 text:'총 대신 포탄을 메고 포대까지 달렸습니다. 이름이 적힌 기록은 거의 남지 않았습니다.',
 medal:'훈장 기록을 찾지 못했습니다.',source:[gov('국가보훈부 히어로드 춘천전투','https://mpva.go.kr/mpva/contents.do?key=2147')]},
{id:'student',name:'학도의용군',sub:'학교를 다니다 전장에 나온 학생들',battles:['hangang','dabudong','angang','pohang','jangsa','armistice'],
 text:'계급도 군번도 없이 싸운 사람이 많았습니다. 전쟁 동안 2만 7천여 명의 학생이 전투에 나섰습니다.',
 textBy:{hangang:'피란길의 학생 200여 명이 수원에 모여 비상학도대를 만들었습니다. 그 가운데 일부는 교복과 교모를 쓴 채 한강 방어선에 섰습니다.',
  pohang:'포항여자중학교를 지키던 학생 71명 가운데 48명이 전사했습니다. 열한 시간 남짓 버티는 동안 시민들이 강을 건너 피할 수 있었습니다.',
  jangsa:'학도병이 중심인 772명이 높은 파도를 헤치고 장사 해안에 내렸습니다. 139명이 전사하고 92명이 다쳤습니다.'},
 medal:'훈장 기록을 찾지 못했습니다. 기록이 없어 인정받지 못한 분이 많습니다.',
 medalBy:{pohang:'이 전투로 훈장을 받은 학도병의 기록은 찾지 못했습니다.',jangsa:'학도병의 서훈 소식은 찾지 못했습니다. (2026년 9월 기준)'},source:[S_STU,news('경북매일','https://www.kbmaeil.com/article/202204260333506',true)]},
{id:'railway',name:'철도 기관사와 철도원',sub:'기관차를 몰고 전장으로 들어간 사람들',battles:['daejeon','retreat14','armistice'],
 text:'병력과 군수품, 피란민을 싣고 전선과 후방을 오갔습니다. 전쟁 동안 철도원 287명이 순직했습니다.',
 medal:'한국 무공훈장을 받은 기록은 찾지 못했습니다.',source:[news('경남신문','https://knnews.co.kr/news/articleView.php?idxno=1419193'),news('서울신문','https://m.go.seoul.co.kr/news/2015/09/18/20150918029026')]},
{id:'nurse',name:'간호장교',sub:'병원을 지킨 사람들',battles:['angang','hyeongsan','armistice'],
 text:'전선 가까운 군 병원에서 밤낮으로 다친 병사를 돌봤습니다. 많은 여학생도 간호원으로 나섰습니다.',
 medal:'훈장 기록을 찾지 못했습니다.',source:[press('156112610'),S_STU]},
{id:'porter',name:'지게부대',sub:'탄약과 주먹밥을 지고 고지에 오른 노무자들',battles:['dabudong','bloodyridge','punchbowl','heartbreak','baekma','jeogyeok','geumseong','armistice'],
 text:'탄약과 물, 주먹밥 40킬로그램 남짓을 지게에 지고 비탈을 올랐습니다. 내려올 때는 다친 병사를 데리고 내려왔습니다.',
 medal:'훈장 기록을 찾지 못했습니다. 몇 분이 돌아가셨는지도 아직 다 알지 못합니다.',source:[news('경북매일','https://www.kbmaeil.com/article/202305310363462',true),news('매일신문','https://www.imaeil.com/page/view/2022071915244508947',true)]},
{id:'sixth',name:'국군 제6사단 장병',sub:'철모에 ‘결사’ 두 글자를 새긴 사람들',battles:['yongmunsan'],lead:'실제 이 전투에 참전한 분들입니다',
 text:'제2연대가 맨 앞에서, 사방을 에워싼 공격을 버텨 냈습니다. 사단은 그 힘으로 다시 일어나 화천 저수지까지 올라갔습니다.',
 medal:'한 분 한 분의 훈장 기록은 모으고 있습니다.',source:[official(223778)]},
{id:'kagnew',name:'에티오피아 강뉴부대',sub:'이 싸움에 나선 사람들',nation:'ET',battles:['bongdang','yoke'],lead:'실제 이 전투에 참전한 분들입니다',
 text:'돌아가지 못한 122명의 이름은 2026년 11월, 고국의 아디스아바바에 세워진 추모의 벽에 새겨졌습니다. 이름을 한 분씩 확인하는 대로 이곳에도 모시겠습니다.',
 medal:'한 분 한 분의 훈장 기록은 모으고 있습니다.',source:[news('파이낸셜뉴스','https://www.fnnews.com/news/202611111340244412'),news('코리아헤럴드','https://www.koreaherald.com/article/10933733')]},
{id:'partisan',name:'유격대원',sub:'섬과 적의 뒤편에 남은 사람들',battles:['retreat14','armistice'],
 text:'1·4 후퇴 뒤 서해의 섬들과 적의 뒤편에 남아 싸웠습니다. 군번이 없어 오랫동안 기록되지 못했습니다.',
 medal:'2025년과 2026년에야 무공훈장을 받은 분들이 있습니다. 더 많은 분의 기록은 아직 찾지 못했습니다.',source:[news('파이낸셜뉴스','https://www.fnnews.com/news/202506111059366212'),news('경인일보','https://www.kyeongin.com/article/1766188')]},
];

// 부대 전체가 '이달의 6·25전쟁영웅'으로 뽑힌 경우 (tools/import_heroes.mjs --official 이 채운다)
/* <UNITS> */
export const UNITS=[
{id:'marine-3-4',name:'해병대 병 3·4기',sub:'제주에서 자원한 청년들',nation:'KR',battles:['incheon','seoul','dosolsan'],where:'인천, 서울, 원산, 도솔산, 장단·사천강',when:'1950년 8월~1953년 7월',key:'1950-08',
 text:'8월에 제주의 청년과 교사, 학생 2,900여 명이 두 번에 걸쳐 자원했습니다. 여성 지원자 126명도 있었습니다. 이들이 인천과 서울, 도솔산의 해병이 되었습니다.',
 medal:'한 분 한 분의 훈장 기록은 모으고 있습니다.',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=274738',opened:true}]},
{id:'jutlandia',name:'병원선 유틀란디아호',sub:'덴마크 병원선',nation:'DK',battles:[],where:'부산과 인천 앞바다',when:'1951년 3월~1953년 8월',key:'1951-03',
 text:'999일 동안 다친 병사와 피란민을 치료했습니다.',
 medal:'한 분 한 분의 훈장 기록은 모으고 있습니다.',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=254009',opened:true}]},
{id:'za-2sq',name:'남아프리카공화국 제2전투비행대대',sub:'남아프리카공화국 공군',nation:'ZA',battles:[],where:'한반도 하늘',when:'1950년 11월 19일~1953년 7월 27일',key:'1950-11',
 text:'정전의 날까지 1만 2천 번 넘게 날아올라 땅 위의 병사들을 도왔습니다.',
 medal:'한 분 한 분의 훈장 기록은 모으고 있습니다.',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=241600',opened:true}]},
{id:'women-volunteers',name:'여성의용군',sub:'육군 여자의용군, 해병대 여군, 공군 여성항공병, 간호장교, 학도의용군',nation:'KR',battles:[],where:'전선과 후방 곳곳',when:'1950년 7월~1953년 7월',key:'1950-07',
 text:'의무가 없는데도 스스로 입대해 싸우고, 부상병을 돌보고, 통신과 보급을 맡았습니다. 1950년 9월 여자의용군교육대가 문을 열었습니다.',
 medal:'한 분 한 분의 훈장 기록은 모으고 있습니다.',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=238163',opened:true}]},
{id:'normash',name:'노르웨이 이동외과병원',sub:'노르웨이 (NORMASH)',nation:'NO',battles:[],where:'동두천',when:'1951년 7월 19일~1954년 10월 18일',key:'1951-07',
 text:'의사와 간호사 623명이 6개월씩 차례로 와서 다친 사람들을 살렸습니다. 외과 수술만 9,600번을 했고, 정전 뒤에는 민간인을 돌봤습니다.',
 medal:'한 분 한 분의 훈장 기록은 모으고 있습니다.',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=225186',opened:true}]},
{id:'pc704',name:'지리산함 57용사',sub:'대한민국 해군 PC-704',nation:'KR',battles:[],where:'원산 앞바다',when:'1951년 12월 26일',key:'1951-12',
 text:'국민 성금으로 들여온 전투함 네 척 가운데 하나입니다. 거센 파도 속에서 적이 바다에 기뢰를 까는 것을 막다가 기뢰에 닿아, 이태영 함장과 승조원 쉰일곱 명이 모두 전사했습니다. 해마다 12월 26일 강릉에서 추모합니다.',
 medal:'한 분 한 분의 훈장 기록은 모으고 있습니다.',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=46720',opened:true}]},
{id:'cadets',name:'육군사관학교 생도 1·2기',sub:'생도전투대대',nation:'KR',battles:[],near:['chuncheon','hangang'],where:'포천 내촌 372고지',when:'1950년 6월 25일~',key:'1950-06',
 text:'임관을 보름 앞둔 1기생과 입교한 지 25일 된 2기생, 모두 539명이 책을 덮고 첫날 전선으로 나갔습니다. 전쟁 동안 245명이 전사했습니다.',
 medal:'한 분 한 분의 훈장 기록은 모으고 있습니다.',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=265213',opened:true}]},
{id:'unit-8240',name:'미군 제8240부대 유격대',sub:'한국인 지원자와 국군·미군 장교',nation:'US',battles:[],where:'동·서해안 섬과 북쪽 후방',when:'1951년 7월~1953년 7월',key:'1951-07',
 text:'고향을 떠나 섬으로 나온 사람들이 스스로 모여 적의 뒤쪽에서 싸웠습니다. 2만여 명이 활동했고 5천여 명이 전사했습니다.',
 medal:'한 분 한 분의 훈장 기록은 모으고 있습니다.',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=262689',opened:true}]},
{id:'pt-boats',name:'해군 어뢰정 편대',sub:'갈매기·기러기·올빼미·제비',nation:'KR',battles:[],where:'서해와 동해의 섬과 바닷가',when:'1952년 4월~',key:'1952-04',
 text:'나무로 만든 작고 빠른 배 네 척이 밤마다 바닷가 가까이 다가갔습니다. 섬을 노리는 배와 포대를 막아 섬사람들을 지켰습니다.',
 medal:'한 분 한 분의 훈장 기록은 모으고 있습니다.',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=247791',opened:true}]},
{id:'belgium-luxembourg',name:'벨기에·룩셈부르크 대대',sub:'벨기에 700명, 룩셈부르크 48명',nation:'BE',battles:['seolmari'],where:'임진강 북쪽 금굴산, 뒤에 철원 학당리와 김화 잣골',when:'1951년 4월 22일~25일',key:'1951-04',
 text:'두 나라가 한 대대를 이루어 왔습니다. 금굴산을 이틀 동안 지켜 옆 부대가 물러날 길을 열어 두었고, 1953년 봄에는 잣골을 55일 동안 지켰습니다.',
 medal:'한 분 한 분의 훈장 기록은 모으고 있습니다.',source:[{name:'국가보훈부 6·25전쟁영웅 공적자료',url:'https://www.mpva.go.kr/mpva/selectBbsNttView.do?key=227&bbsNo=83&nttNo=245416',opened:true}]},
];
/* </UNITS> */

// 함께 싸운 나라의 부대가 이 전투에서 한 일은 nations.js 의 이야기(STORIES)에서 읽는다.
// 여기에는 기록으로 확인된 부대 표창만 적는다: [전투][나라] = [글, 출처]
const AWM=news('호주전쟁기념관 부대표창 원문','https://www.awm.gov.au/encyclopedia/pow/korea/3rar_citation');
const CITED={
gimnyangjang:{TR:['이 전투로 대한민국 정부와 미국 정부의 부대 표창을 받았습니다.',official(269702)]},
gapyeong:{AU:['이 전투로 미국 대통령 부대표창을 받았습니다.',AWM],CA:['캐나다 부대로는 처음으로 미국 대통령 부대표창을 받았습니다.',official(276764)],US:['이 전투로 미국 대통령 부대표창을 받았습니다.',AWM]},
harry:{GR:['마지막 밤을 지킨 그리스 중대가 미국 부대표창을 받았습니다.',news('영문 위키백과 「Outpost Harry」','https://en.wikipedia.org/wiki/Outpost_Harry')]},
dosolsan:{KR:['국군 해병대 제1연대가 이 전투로 대통령 부대 표창을 받았습니다.',enc('E0015727')]},
};
export const citedAt=(battleId,nation)=>CITED[battleId]&&CITED[battleId][nation]||null;
// {nation, unit, did, cited, source:[…]}  나라 목록은 campaign.js 를 따른다
export function alliesOf(battleId){
 const b=byId(battleId); if(!b)return [];
 return storiesOf(battleId).filter(s=>b.nations.includes(s.nation)).map(s=>{
  const c=citedAt(battleId,s.nation);
  return {nation:s.nation,unit:s.unit,did:s.did||s.close,cited:c?c[0]:'',source:[s.source,...(c?[c[1]]:[])].filter(Boolean)};
 });
}

// ── 화면에 쓰는 제목. 한 분 한 분의 단계(A·B·C)가 정한다
const PLACE={hungnam:['이 작전에','함께한'],armistice:['마지막 전투에','참전한']};          // '이 전투에 참전한' 이 맞지 않는 곳
const place=id=>PLACE[id]||['이 전투에','참전한'];
export const SEARCHING='이 전투에서 훈장을 받은 분들의 기록을 찾고 있습니다.';
const LAST_DAY=['마지막 날의 이름들','마지막 날까지 전선에 있던 분들의 기록을 찾고 있습니다.'];       // 정전은 싸움의 이름이 아니다
export const searching=id=>id==='armistice'?LAST_DAY[1]:SEARCHING;
export const TELL_US='알고 계신 이름이 있다면 들려주세요.';
export const withTitle=id=>place(id)[0]+' 함께한 분들';
export const NEAR='같은 무렵, 가까운 곳에서 싸운 영웅입니다';
// 첫머리 제목: 훈장이 확인된 분이 있으면 그 분들을 앞세운다
export function headTitle(battleId,sure,all){
 const [at,did]=place(battleId);
 if(sure)return `실제 ${at} 참전해 훈장을 받은 영웅은 ${sure>1?'이분들':'이분'}입니다`;
 return all?`실제 ${at} ${did} ${all>1?'분들':'분'}입니다`:battleId==='armistice'?LAST_DAY[0]:'이 전투의 이름들';
}
// 한 분의 쪽 맨 위에 놓는 제목
export function personTitle(h,battleId){
 const lv=levelAt(h,battleId),[at]=place(battleId);
 if(lv==='A')return `실제 ${at} 참전해 훈장을 받은 영웅입니다`;
 return `실제 ${at} 참전한 ${lv==='B'||h.medal?'영웅':'분'}입니다`;
}

// ── 낱말 도구
export function josa(w,pair){const [a,b]=pair.split('/'),c=(w||'').replace(/[^가-힣0-9A-Za-z]+$/,'').slice(-1),k=c.charCodeAt(0)-0xAC00;return w+((k>=0&&k<11172)?(k%28?a:b):b);}
const ONE=['','한','두','세','네','다섯','여섯','일곱','여덟','아홉'],TEN=['','열','스물','서른','마흔','쉰','예순','일흔','여든','아흔'];
export function ageWord(n){if(!(n>0&&n<100))return '';const t=TEN[n/10|0],o=ONE[n%10];return n===20?'스무 살':t+o+' 살';}
export function yearOf(battleId){const b=byId(battleId);return b?+String(b.date.from).slice(0,4):null;}
export function ageLine(h,battleId){
 if(!h.born)return '';
 const y=yearOf(battleId),n=y?y-h.born:0,note=h.bornNote?` (${h.bornNote})`:'';
 return `${h.born}년생${note}`+(n>0?`, 당시 ${ageWord(n)} 안팎`:'');
}
export function lifeLine(h){
 const y=h.died?h.died+'년 ':'';
 if(h.how)return y+h.how;                       // 순직, 순국, 실종
 if(h.fallen===false)return y?y+'별세':'고인';
 return h.basis==='전사'?y+'전사':y+'세상을 떠남';
}
export function rankLine(h){return [h.rank+(h.rankNote?` (${h.rankNote})`:''),h.unit].filter(Boolean).join(' · ');}
export function honorLine(h){if(!h.honor)return '';const [y,m]=h.honor.split('-');return `국가보훈부 ‘이달의 6·25전쟁영웅’ ${y}년 ${+m}월`;}
// 이 전투에서 이 분의 단계: 공로가 확인된 전투가 아니면 한 단계 낮춰 말한다
export function levelAt(h,battleId){
 if(h.levels)return h.levels[battleId]||'C';
 return h.level==='A'&&h.awardBattle!==battleId?'C':h.level;
}
// 받은 훈장 모두: awards:[[이름, 해|null, 추서]] 가 있으면 그것을, 없으면 medal·medals 를 쓴다
const awardsOf=h=>h.awards||(h.medals||[h.medal]).filter(Boolean).map(m=>[m,m===h.medal?h.awardYear:null,!!h.posthumous]);
const TIMES=['','','두 번','세 번','네 번'];
function medalNames(list){
 const n=new Map(); for(const [m] of list)n.set(m,(n.get(m)||0)+1);
 return [...n].map(([m,k])=>k>1?`${m}(${TIMES[k]})`:m).join(', ');
}
// '1951년 화랑무공훈장을 받았고, 1953년 충무무공훈장이 추서됐습니다.'
export function medalLine(h){
 const L=awardsOf(h); if(!L.length)return '';
 const live=L.filter(a=>!a[2]),post=L.filter(a=>a[2]),yr=l=>l.length===1&&l[0][1]?l[0][1]+'년 ':'';
 const a=live.length?`${yr(live)}${josa(medalNames(live),'을/를')} 받았`:'',b=post.length?`${yr(post)}${josa(medalNames(post),'이/가')} 추서됐습니다.`:'';
 return a&&b?`${a}고, ${b}`:a?a+'습니다.':b;
}
export function awardLine(h,battleId){
 const lv=levelAt(h,battleId),L=awardsOf(h),y=h.awardYear?h.awardYear+'년 ':'',at=place(battleId)[0];
 if(h.awardText&&(h.awardBattle===battleId||!h.awardBattle))return h.awardText;
 if(lv==='A'&&h.medal){
  const rest=L.filter(a=>a[0]!==h.medal||a[1]!==h.awardYear),more=rest.length?` ${josa(medalNames(rest),'도/도')} 받았습니다.`:'';
  return (h.posthumous?`이 전투의 공로로 ${y}${josa(h.medal,'이/가')} 추서됐습니다.`:`이 전투의 공로로 ${y}${josa(h.medal,'을/를')} 받았습니다.`)+more;
 }
 if(!L.length)return at+' 참전했습니다.';
 if(lv==='B')return (L.length>1?`${at} 참전했습니다. ${medalLine(h)}`:`${at} 참전했고 ${medalLine(h)}`)+' 훈장을 받은 전투는 확인하고 있습니다.';
 if(h.awardBattle&&h.awardBattle!==battleId&&h.medal){
  const b=byId(h.awardBattle);
  return `${at} 참전했습니다. ${josa(h.medal,'은/는')} ${b?b.short||b.name:'다른 전투'}의 공로로 ${h.posthumous?'추서됐습니다':'받았습니다'}.`;
 }
 return `${at} 참전했습니다. ${medalLine(h)}`;
}
export function deedsAt(h,battleId){return h.deedsBy&&h.deedsBy[battleId]||h.deeds;}
export const heroById=id=>HEROES.find(h=>h.id===id)||null;

// ── 이 전투의 기록 한 벌
// {title, mode:'heroes'|'people'|'names', note, people, sure:[훈장이 확인된 분], along:[함께한 분], near:[{person,where,when}], groups, units, nations, roll, battle}
const RANK={A:0,B:1,C:2};
export function recordsFor(battleId,{all=false}={}){
 const b=byId(battleId);
 if(!b)return {title:'이 전투의 이름들',mode:'names',note:SEARCHING,people:[],sure:[],along:[],near:[],groups:[],units:[],nations:[],roll:[],battle:null,certain:0};
 // 한국 분이 먼저, 그 안에서 훈장이 확인된 분이 먼저, 그다음은 적힌 순서
 const people=HEROES.filter(h=>h.battles.includes(battleId)).map((h,i)=>({h,i,k:(h.nation==='KR'?0:10)+RANK[levelAt(h,battleId)]})).sort((x,y)=>x.k-y.k||x.i-y.i).map(x=>x.h);
 const sure=people.filter(h=>levelAt(h,battleId)==='A'),along=people.filter(h=>!sure.includes(h));
 const mode=sure.length?'heroes':people.length?'people':'names';
 // 가까운 곳에서 싸운 분: 이 전투에 참전한 분이 아니다. 많아야 세 분, 이 전투의 분들이 세 분 이상이면 기록실(all)에서만
 const near=all||people.length<3?HEROES.filter(h=>h.near&&h.near.includes(battleId)&&!h.battles.includes(battleId)).sort((x,y)=>(x.nation!=='KR')-(y.nation!=='KR')).slice(0,3).map(person=>({person,where:person.where||'',when:person.when||''})):[];
 const groups=[...GROUPS,...UNITS].filter(g=>g.battles.includes(battleId)).map(g=>({...g,text:g.textBy&&g.textBy[battleId]||g.text,medal:g.medalBy&&g.medalBy[battleId]||g.medal}));
 const nations=alliesOf(battleId);
 return {title:headTitle(battleId,sure.length,people.length),mode,note:mode==='names'?searching(battleId):'',people,sure,along,near,groups,units:b.ours.slice(),nations,roll:b.nations.slice(),battle:b,certain:sure.length};
}
// 마흔다섯 전투 밖에서 싸운 분들(battles 가 빈 분), 날짜순
const HELPED=new Set(['hong-eunhye','kim-jaeok']);                                 // 총을 들지 않고 힘을 보탠 분
export const nearTitle=h=>HELPED.has(h.id)?'같은 무렵, 가까운 곳에서 힘을 보탠 영웅입니다':NEAR;
export const outsideTitle=h=>HELPED.has(h.id)?'싸움터 밖에서 힘을 보탠 영웅입니다':'마흔다섯 전투 밖에서 싸운 영웅입니다';
export const outside=()=>[...HEROES,...UNITS].filter(h=>!h.battles.length).sort((a,b)=>(a.key||'').localeCompare(b.key||''));
export const groupById=id=>[...GROUPS,...UNITS].find(g=>g.id===id)||null;
// 실제로 싸운 때와 곳을 한 줄로: '1953년 6월, 강원 인제 812고지'
export function whereLine(h){
 const w=(h.when||'').split(', '),p=(h.where||'').split(', ');
 return (w.length>1&&w.length===p.length?w.map((x,i)=>x+' '+p[i]).join(', '):[h.when,h.where].filter(Boolean).join(', ')).replace(/\s*~\s*/g,'–');
}
export const battlesOf=h=>h.battles.map(id=>byId(id)).filter(Boolean);
export {BATTLES,byId};
