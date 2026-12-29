# 간판 글자 표: 이름 → (칸 번호, 줄). 한 칸(256x256)에 네 줄(4:1). neg = 어두운 바탕에 밝은 글자
SIGN_ROWS=[
 ('BlackHanSans',False,['춘천 여관','철물점','이발관','사진관']),
 ('SongMyung',False,['쌀 상회','약방','국밥','서점']),
 ('NotoSerifKR-900',True,['시계 수리','양복점','우체국','역전 다방']),
 ('SongMyung',False,['춘천','홍천','서울','의정부']),
 ('SongMyung',False,['다부동','왜관','대구','낙동강']),
 ('SongMyung',False,['장진','하갈우리','흥남','함흥']),
 ('SongMyung',False,['지평리','원주','인천','평양']),
 ('SongMyung',False,['판문점','철원','문산','압록강']),
 ('NanumBrush',False,['천막촌','대장간','방앗간','진료소']),
 ('NanumBrush',False,['학교','장터','역참','수련장']),
 ('BlackHanSans',False,['지뢰 위험','정지','보급소','급수장']),
 ('BlackHanSans',False,['구호품','탄약','의약품','식량']),
]
L0=20
SIGN={t:(L0+i,k,neg) for i,(f,neg,r) in enumerate(SIGN_ROWS) for k,t in enumerate(r)}
EXTRA=['window','tin','gate','dancheong']     # 간판 다음에 오는 칸
EXLAY={n:L0+len(SIGN_ROWS)+i for i,n in enumerate(EXTRA)}
