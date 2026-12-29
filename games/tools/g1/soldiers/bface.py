"""상반신 얼굴의 디자인한 도트. 눈은 가까운 쪽(near, 15칸)과 먼 쪽(far, 12칸)을 따로 그린다. 오른쪽이 코(near)·바깥(far).
글자: K 속눈썹·테, k 옅은 눈두덩 선, W 흰자, w 흰자 그늘, D 동공, I 눈동자, L 눈동자 밝은 아래, H 빛점, l 아래 눈꺼풀, B 눈썹, b 눈썹 밝은 결,
      M 입 선, m 옅은 입 선, O 입 안, T 이, t 이 그늘, r 혀, s 살 그늘, S 짙은 살 그늘, h 살 빛, p 볼 홍조, G 수염, g 옅은 수염, . 그대로"""
EYES={
 # 둥글고 맑은 눈(젊은 장교)
 'calm':dict(
  near=['....kkkkkkk....','...............','...KKKKKKKKKK..','..KKKKKKKKKKKK.','KKKwwwDDDDDwwKK','KK.wWDDDDHHDwWK','...WWDDDDHHDWw.','...WWDDDDDDDWW.','...WWIDDDDDIWw.','...wWIIDDDIIW..','....wLLIIILLw..','.....wLLLLLw...','......lllll....'],
  far =['...kkkkkk...','............','..KKKKKKKK..','.KKKKKKKKKK.','KKwDDDDDwwKK','K.wDDDHHDwK.','..WDDDHHDW..','..WDDDDDDW..','..WIDDDDIw..','..wIIDDIIw..','...LLIILL...','....LLLL....','....llll....']),
 # 곧은 눈꺼풀, 말수 적은 어른
 'sharp':dict(
  near=['...............','...kkkkkkkkk...','...............','..KKKKKKKKKKK..','KKKKKKKKKKKKKK.','.KKwIDDDDDIwKKK','..KwWDDDHHDWwK.','...WWDDDHHDWW..','...wWIDDDDIWw..','....wLIIIILw...','.....LLLLLL....','......llll.....','...............'],
  far =['............','..kkkkkkk...','............','.KKKKKKKKK..','KKKKKKKKKKK.','KwIDDDDIwKK.','.WDDDHHDWK..','.WDDDHHDW...','.wIDDDDIw...','..wLIILw....','...LLLL.....','....lll.....','............']),
 # 크고 동그란 눈(소년)
 'big':dict(
  near=['....KKKKKKKK...','..KKKKKKKKKKKK.','.KKKwwDDDDDwwKK','.KwWWDDDDHHDWwK','...WWDDDDHHDWW.','...WWDDDDDDDWW.','...WWDDDDDDDWW.','...WWIDHDDDIWW.','...wWIIDDDIIWw.','....WLLIIILLW..','....wwLLLLLww..','......lllll....','...............'],
  far =['...KKKKKKK..','.KKKKKKKKKK.','KKwDDDDDwwKK','KwWDDDHHDWwK','..WDDDHHDWW.','..WDDDDDDWW.','..WDDDDDDWW.','..WIDHDDIWW.','..wIIDDIIWw.','...LLIILLW..','...wLLLLw...','....llll....','............']),
 # 속눈썹이 긴 눈
 'fem':dict(
  near=['...kkkkkkkk....','...KKKKKKKKKK..','KKKKKKKKKKKKKK.','.KKKwwDDDDDwKKK','KKKwWDDDDHHDwWK','.K.WWDDDDHHDWW.','...WWDDDDDDDWW.','...WWDDDDDDDWW.','...wWIDDDDDIWw.','....WIIDHDIIW..','....wLLIIILLw..','.....KLLLLLK...','......lllll....'],
  far =['...kkkkkk...','..KKKKKKKK..','.KKKKKKKKKKK','KKwDDDDDwKKK','K.wDDDHHDwKK','..WDDDHHDWK.','..WDDDDDDW..','..WDDDDDDW..','..wIDDDDIw..','..WIIDHIIW..','...LLIILL...','...KLLLLK...','....llll....']),
 # 힘을 준 속눈썹 눈
 'femtense':dict(
  near=['...............','.kkkkkkkk......','KKKK......kkk..','KKKKKKKKKK.....','.KKKKKKKKKKKKK.','KKKKwDDDDKKKKKK','K.wWDDDDHHDwKK.','...WWDDDHHDWW..','...WWDDDDDDWW..','...wWIDDDDIWw..','....wLIIIILw...','.....KLLLLK....','......llll.....'],
  far =['............','....kkkkkkk.','.kkk.....KKK','....KKKKKKKK','.KKKKKKKKKKK','KKKKDDDDwKK.','.KwDDDHHDwK.','..WDDDHHDW..','..WDDDDDDW..','..wIDDDDIw..','...wLIILw...','...KLLLLK...','....llll....']),
 # 눈꼬리에 주름이 진 작은 눈
 'old':dict(
  near=['...............','...kkkkkkkkk...','.kk.........k..','..KKKKKKKKKKK..','.KKKKKKKKKKKKK.','K.KwDDDDDDwKK..','k..wDDDHHDw....','.k.wIDDHHDw....','k...LIDDDIL....','.....LLLLL.....','....kkkkkkk....','..kk.......kk..','...............'],
  far =['............','..kkkkkkk...','.k.......kk.','..KKKKKKKK..','.KKKKKKKKKK.','.KwDDDDDwK.K','..wDDHHDw..k','..wIDHHDw.k.','...LIDDIL..k','....LLLL....','...kkkkkk...','..k......k..','............']),
 # 눈을 가늘게 뜬 능청스러운 눈
 'sly':dict(
  near=['...............','..kkkkkkkkkk...','.k..........k..','...............','.KKKKKKKKKKKK..','KKKKKKKKKKKKKK.','.KwIDDDDDIwKKK.','..WIDDDHHIWw...','..wLIDDHHLw....','...lLLLLLl.....','....lllll......','...............','...............'],
  far =['............','..kkkkkkkk..','.k........k.','............','.KKKKKKKKKK.','KKKKKKKKKKK.','KwIDDDDIwKK.','.WIDDHHIW...','.wLIDHHLw...','..lLLLLl....','...llll.....','............','............']),
 # 힘을 준 눈: 눈꺼풀이 코 쪽으로 내려온다
 'tense':dict(
  near=['...............','..kkkkkkkkk....','............k..','KKKKK..........','.KKKKKKKKKK....','..KKKKKKKKKKKK.','..KwWIDDDDKKKKK','...wWDDDHHDWwK.','...WWDDDHHDWW..','...wWIDDDDIWw..','....wLIIIILw...','.....lllllll...','...............'],
  far =['............','...kkkkkkkk.','..k.........','.......KKKKK','....KKKKKKK.','.KKKKKKKKKK.','KKKKDDDDIwK.','.KwDDDHHDw..','..WDDDHHDW..','..wIDDDIw...','...wLILw....','...lllll....','............']),
 # 감고 웃는 눈
 'happy':dict(
  near=['...............','...............','...............','...............','.....KKKKKK....','...KKKKKKKKKK..','..KKK......KKK.','.KK..........KK','.K............K','...............','....kkkkkkk....','...............','...............'],
  far =['............','............','............','............','...KKKKKK...','.KKKKKKKKK..','KKK.....KKK.','KK........KK','............','............','...kkkkk....','............','............']),
 # 부드럽게 웃는 눈
 'soft':dict(
  near=['...kkkkkkkkk...','...............','...............','...KKKKKKKKK...','.KKKKKKKKKKKKK.','KKKwDDDDDDDwKKK','K.wWDDDDHHDWwK.','...WDDDDHHDWW..','...wIDDDDDDIw..','....LIIDDIILl..','...llLLLLLLl...','.....lllll.....','...............'],
  far =['..kkkkkkkk..','............','............','..KKKKKKK...','.KKKKKKKKKK.','KKwDDDDDwKK.','K.WDDDHHDWK.','..WDDDHHDW..','..wIDDDDIw..','..lLIDDIL...','...lLLLLl...','....llll....','............']),
 # 눈길을 떨군 눈
 'down':dict(
  near=['...............','..kkkkkkkkkk...','.k..........k..','...............','...............','.KK..........K.','.KKKK......KKKK','..KKKKKKKKKKKK.','....KKKKKKKK...','....wIDDDDIw...','.....LIIIIL....','......llll.....','...............'],
  far =['............','..kkkkkkkk..','.k........k.','............','............','K.........KK','KKK.....KKK.','.KKKKKKKKK..','...KKKKKK...','...wIDDIw...','....LIIL....','.....ll.....','............']),
}
BROWS={
 'flat':dict(near=['......BBBBBBB..','...BBBBBBBBBBB.','.BBBBBBB...BBBB','BBBB...........'],far=['.BBBBBBB....','BBBBBBBBBB..','BBB...BBBBB.','.........BB.']),
 'firm':dict(near=['...BBBBBBBB....','.BBBBBBBBBBBBB.','BBBB....BBBBBBB','...........BBB.'],far=['...BBBBBBBB.','.BBBBBBBBBBB','BBBBBB....BB','.BBB........']),
 'stern':dict(near=['BBBBB..........','.BBBBBBBBB.....','...BBBBBBBBBB..','.......BBBBBBBB','...........BBB.'],far=['.......BBBBB','....BBBBBBB.','.BBBBBBBBB..','BBBBBBB.....','.BBB........']),
 'worry':dict(near=['.........BBBB..','......BBBBBBBB.','...BBBBBBBBB...','.BBBBBBB.......','BBBB...........'],far=['..BBBB......','.BBBBBBBB...','...BBBBBBBB.','.......BBBBB','..........BB']),
 'arch':dict(near=['....BBBBBBB....','..BBBBBBBBBBB..','.BBBB.....BBBB.','BB...........B.'],far=['...BBBBBB...','.BBBBBBBBB..','BBBB...BBBB.','B.........BB']),
 'thick':dict(near=['....BBBBBBBBB..','..BBBBBBBBBBBBB','.BBBBBBBBBBBBBB','BBBBBBB...BBBB.','BBB............'],far=['.BBBBBBBB...','BBBBBBBBBBB.','BBBBBBBBBBB.','.BB...BBBBBB','.........BBB']),
 'thickstern':dict(near=['BBBBBB.........','BBBBBBBBBBB....','..BBBBBBBBBBBB.','.....BBBBBBBBBB','.........BBBBB.'],far=['......BBBBBB','...BBBBBBBBB','.BBBBBBBBBB.','BBBBBBBB....','.BBBB.......']),
 'thin':dict(near=['.....BBBBBBB...','..BBBBBBBBBBBB.','.BBB........BB.'],far=['...BBBBBB...','.BBBBBBBBBB.','.B.......BB.']),
 'thinworry':dict(near=['........BBBBB..','....BBBBBBBBBB.','..BBBBBB.......','.BBB...........'],far=['..BBBBB.....','.BBBBBBBBB..','.......BBBB.','.........BBB']),
 'thinstern':dict(near=['.BBB...........','..BBBBBBB......','.....BBBBBBBBB.','.........BBBBB.'],far=['........BBB.','.....BBBBBB.','.BBBBBBBB...','.BBBB.......']),
}
NOSE={
 'std':['...s....','...s....','..hhs...','..hhhs..','..hhss..','S.sssS..','.SS.SS..'],
 'small':['........','........','........','..hh....','..hhs...','...sS...','..S.S...'],
 'big':['...ss....','...ss....','..hhss...','..hhhss..','.hhhhss..','ShhhssS..','SssssssS.','.SS..SS..'],
}
MOUTH={
 'line':['.MMMMMMMMM..','M.........M.','...ssssss...','....ssss....'],
 'firm':['..MMMMMMMM..','MM........MM','............','...ssssss...'],
 'pout':['...MMMMMM...','.MM......MM.','...ssssss...','....ssss....'],
 'grit':['.MMMMMMMMMM.','MTTTtTTtTTTM','MTTTtTTtTTTM','.MMMMMMMMMM.','...SSSSSS...'],
 'smile':['M..........M','MM........MM','.MMMMMMMMMM.','............','...ssssss...'],
 'half':['..........M.','.........MM.','.MMMMMMMMM..','M...........','...sssss....'],
 'grin':['MMMMMMMMMMMMM','MTTTTTTTTTTTM','.MTTTTTTTTTM.','.MOOrrrrrOOM.','..MOrrrrrOM..','...MMMMMMM...','....sssss....'],
 'laugh':['MMMMMMMMMMMMM','MTTTTTTTTTTTM','MOTTTTTTTTTOM','.MOOOOOOOOOM.','.MOOrrrrrOOM.','..MOrrrrrOM..','...MMMMMMM...','....sssss....'],
 'lips':['............','..MMMMMMMM..','.M..RRRR..M.','...RRRRRR...','....ssss....'],
 'lipsmile':['M..........M','.MMMMMMMMMM.','...RRRRRR...','....RRRR....','....ssss....'],
 'lipstense':['............','..MMMMMMMM..','MM.RRRRRR.MM','....RRRR....','....ssss....'],
 'sad':['...MMMMMM...','.MMM....MMM.','M..........M','...ssssss...'],
 'shout':['..MMMMMMMM..','.MTTTTTTTTM.','.MOOOOOOOOM.','.MOOrrrrOOM.','.MOrrrrrrOM.','..MMMMMMMM..','...SSSSSS...'],
}

# 수염: 콧수염은 코와 입 사이, 턱수염은 턱 끝에 놓는다
TASH={
 'thick':['...GGGG.GGGG...','.GGGGGGGGGGGGG.','GGGG.......GGGG','GG...........GG'],
 'thick_s':['...GGGG.GGGG...','GGGGGGGGGGGGGGG','GGG.........GGG'],
 'bushy':['...GGGGGGGGGG...','..GGGGGGGGGGGG..','.GGGGGGGGGGGGGG.','GGGGGGgggGGGGGGG','GGG..........GGG'],
 'bushy_s':['...GGGGGGGGGG...','.GGGGGGGGGGGGGG.','GGGGGGgggGGGGGGG','GG............GG'],
 'wing':['.....GGG.GGG....','...GGGGGGGGGGG..','G.GGGGGG.GGGGGG.','GGGGG.......GGGG','.GG..........GG.'],
 'wing_s':['G....GGG.GGG...G','GGGGGGGGGGGGGGGG','.GGGGG.....GGGG.'],
 'thin':['..GGGGG.GGGGG..','.GG..........G.'],
 'thin_s':['..GGGGG.GGGGG..','GG...........GG'],
 'grey':['...GGG...GGG...','..GGGGGGGGGGGG.','.GGg.......gGG.','.Gg.........gG.'],
 'grey_s':['...GGG...GGG...','..GGGGGGGGGGG..','.GGG.......GGG.'],
}
CHIN={
 'goat':['..GGGGGGG..','.gGGGGGGGg.','.gGGGGGGGg.','..gGGGGGg..','..ggGGGg...','...gGGg....','....gg.....'],
 'short':['gGGGGGGGGGg','.gGGGGGGGg.','..ggGGGgg..','....ggg....'],
}
FRECK=['s...s.....','...s...s..','.s...s....']
