# 사용한 자료와 이용 조건

| 파일 | 출처 | 조건 |
|---|---|---|
| shared/vendor/three* | three.js r188 | MIT |
| shared/vendor/rapier3d.mjs | Rapier 0.21 | Apache-2.0 |
| shared/fonts/* | Noto Sans KR, Noto Serif KR, Gowun Batang, Black Han Sans, Do Hyeon, Nanum Brush Script, East Sea Dokdo, Song Myung, Galmuri | SIL OFL 1.1 |
| shared/img/leo_*, leon_* | 오레 주식회사 캐릭터 (의뢰인 소유) | 의뢰인 |
| g2/assets/view/dev/* (개발용 보기 화면 배경) | Poly Haven HDRI: waterbuck_trail, kloppenheim_01, rogland_moonlit_night, snowy_hillside_02 | CC0 |
| g2/assets/view/arm_* (손·장갑·소매) | MakeHuman/MPFB2 기본 몸(hm08)의 손을 바탕으로 직접 만듦 | CC0 |
| g2/assets/view/m1903a4* 등 무기 | 직접 만듦 (tools/g2/view/*.py) | 자체 |
| g2/assets/fx/* (폭발·불·연기·흙먼지·물기둥·총구 불빛 그림 묶음) | 직접 만든 유체 모의실험과 부피 광선 그리기로 만듦 (tools/g2/fx/sim.cpp, scenes.h, flash.py, pack.py). 바깥 자료를 쓰지 않음 | 자체 |
| g1/assets/units/*, g1/assets/units/bust/*, g1/assets/portraits/* | 그림·모델·도구 모두 직접 만듦 (tools/g1/soldiers/*.py, px.c) | 자체 |
| 위 병사들의 뼈대 움직임(걷기, 달리기, 던지기 따위의 관절 각도만 참고해 다시 만듦. 원본 파일은 게임에 싣지 않음) | KayKit Character Animations 1.1 (Kay Lousberg, www.kaylousberg.com) | CC0 |
| shared/fonts/record-*.woff2 (참전국 인사말 글자만 추림) | Noto Serif, Noto Serif Ethiopic, Noto Serif Thai, Noto Serif Devanagari (npm @fontsource 묶음) | SIL OFL 1.1 |
| shared/record_img/* (종이, 한지, 석판, 천, 먹·연필 산줄기) | 직접 만듦 (art/record/src/textures.py, 수식으로 그린 무늬) | 자체 |
| shared/record_scenes.js 의 새벽 마을 영상(후원 영상 자리) | 직접 그림(코드로 그리는 움직임) | 자체 |
| shared/heroes.js 의 인물 사실 | 국가보훈부 6·25전쟁영웅 공적자료, 한국민족문화대백과사전 등. 분마다 출처를 함께 적음. 문장은 새로 씀 | 사실 정보(원문·사진은 싣지 않음) |
| g2/assets/ui/town/* (돌아온 마을의 지형·집·나무·사람, town.json 과 무늬 묶음) | 모양은 직접 만듦 (tools/g2/town/*.py). 무늬 바탕은 Poly Haven: thatch_roof_angled, roof_slates_02, rough_plaster_broken, clay_plaster, white_rough_plaster, old_planks_02, brown_planks_03, old_stone_wall, brown_mud_dry, rough_linen, worn_corrugated_iron, weathered_planks, rubble, mossy_cobblestone, japanese_zelkova_bark, burned_ground_01, leafy_grass, sparse_grass, dirt_floor, rocky_gravel, farm_soil | CC0 |
| g2/assets/ui/map/relief.webp (작전 지도의 입체 지형) | shared/korea.js 의 높이 자료로 직접 그림 (tools/g2/ui/relief.py) | 자체 |
| g2/assets/ui/title/logo.webp, g2/assets/ui/tex/* (제목 글씨, 캔버스·종이·강철 무늬) | 직접 그림 (tools/g2/ui/logo.py, textures.py). 글씨 바탕은 Black Han Sans | SIL OFL 1.1 |
| g2/assets/ui/title/back.webp, g2/assets/ui/photo/* | 이 게임의 3D 장소를 엔진에서 찍음 (tools/g2/ui/photos.mjs) | 자체 |
| g2/assets/ui/title/front.webp, g2/assets/ui/portrait/* (참매의 뒷모습, 부대원 얼굴) | MakeHuman/MPFB2 기본 몸(hm08)을 바탕으로 옷·철모·그물·머리카락을 직접 만들어 그림 (tools/g2/ui/{studio,person,wear,portraits,title_front}.py). 천 무늬 hessian_230, 하늘빛 kloofendal_overcast_puresky (Poly Haven) | CC0 |
| shared/korea.js 의 해안선·국경 | Natural Earth 1:10m (npm world-atlas 2 묶음) | Natural Earth 는 공공저작물, 묶음은 ISC |
| shared/korea.js 의 강·호수·산줄기 | 공개 고도 자료로 물길과 능선을 직접 계산해 점으로 옮김 (art/history/tools). 참고한 고도: AWS Terrain Tiles 의 SRTM(NASA·USGS), ETOPO1(NOAA). 비교용: Natural Earth 강·호수. 고도 그림 자체는 싣지 않음 | 공공저작물 |
| shared/korea.js 의 전선 | 국가기록원 「6·25전쟁」의 선 이름을 지명 좌표로 이은 약도. 직접 그림 | 자체(사실 정보) |
| shared/campaign.js, spec/history_brief.md 의 전투 사실 | 국가기록원, 한국민족문화대백과사전, 국가보훈부 공적자료, 유엔·참전국 공공 자료, 위키백과. 전투마다 출처를 함께 적음. 문장은 새로 씀 | 사실 정보(원문·사진은 싣지 않음) |
| shared/nations.js 의 국기 | 각 나라의 공식 비율과 색으로 직접 그린 SVG (art/history/parts/flags.js) | 자체 |
| shared/nations.js 의 인사말·이야기 | 직접 씀. 말하는 병사는 지어낸 사람, 부대와 있었던 일은 출처에 따름 | 자체 |
| shared/music/*.mp3 (곡·편곡·연주 프로그램) | 직접 작곡하고 코드로 연주·녹음함 (tools/audio/music_*.py, song.py, solo.py, drums.py). 주제 "이름 없는 능선"은 새로 지은 가락 | 자체 |
| 위 곡 가운데 추모·정전에 나오는 아리랑 가락 | 전래 민요 | 저작권 없음 |
| 위 곡의 현·관·건반·타악기 소리 재료 | VSCO 2 Community Edition, VCSL (Sam Gossner / Versilian Studios). npm 묶음 @minicut/music-samples-1·-2 1.0.0, tiny-orchestra 0.2.0, @kition/resource-instruments-flute·-strings·-zither 1.0.0 으로 받음 | CC0 1.0 |
| 위 곡의 합창 한 겹·첼레스타·기타 소리 재료 | FluidR3_GM.sf2 (Frank Wen, 공동 작업자) | MIT |
| 대금·해금 등 독주 합성에 참고한 배음 자료 | @supersynth/instruments 0.5.1 (숫자 자료만 읽음) | CC0 1.0 |
| 북·심벌에 섞은 첫소리 | supersonic-scsynth-samples 0.107.2 (Sonic Pi 표본) | CC0 1.0 |
| shared/sfx/*.mp3 (효과음, 배경음) | 대부분 식으로 직접 합성 (tools/audio/sfx_*.py). 총성·종이·발소리·유리·물·새·바람 일부에 녹음을 섞음: game-sound-effects 0.2.6 (Kenney, OpenGameArt, Freesound 의 CC0 소리 모음), @fastmotion/sfx 0.7.0 의 소리 | 합성은 자체, 녹음은 CC0 1.0 |
| g1/css/title/*, g1/css/map/*, g1/css/tex/*, g1/css/*.css 와 g1/js/ui/tex.js 안의 무늬(제목 글씨, 저녁 하늘, 전황 지도, 캔버스·종이·쇠 틀, 기호, 천막 안, 병사 얼굴) | 점 하나하나 직접 그림 (art/g1ui/tools/*.py). 지도의 해안·강·산줄기는 shared/korea.js, 병사 얼굴의 바탕은 g1/assets/portraits | 자체 |
| g1/js/data/story.js, says.js, vehnotes.js, roster.js 의 이야기·대사·인물 | 새로 씀. 부대와 인물은 지어낸 것, 날짜·곳·결과는 shared/campaign.js 의 출처를 따름 | 자체 |
| g2/assets/env/ground/*, g2/assets/env/surf/* (전장의 땅·겉면 무늬) | Poly Haven: asphalt_snow, brick_gravel, brown_mud_03, brown_mud_dry, brown_mud_rocks_01, burned_ground_01, coast_sand_01, coast_sand_rocks_02, forrest_ground_01, ganges_river_pebbles, road_damaged, rock_face_03, rocks_ground_02, snow_02, snow_03, square_cobblestone, brown_planks_03, castle_brick_07, castle_wall_slates, cobblestone_floor_08, concrete_layers_02, cracked_concrete_wall, dark_wooden_planks, green_metal_rust, grey_roof_tiles, hessian_380, japanese_stone_wall, large_sandstone_blocks_01, pine_bark, red_brick_03, reed_roof_04, rough_plaster_broken, rough_wood, rust_coarse_01, thatch_roof_angled, white_rough_plaster, worn_asphalt, worn_brick_wall, worn_corrugated_iron, worn_mossy_plasterwall (tools/g2/env/pack_ground.py, pack_surf.py 로 줄이고 묶음) | CC0 |
| g2/assets/env/sky/* (전장의 하늘) | Poly Haven HDRI: citrus_orchard_road_puresky, farm_field_puresky, kloofendal_overcast_puresky, kloppenheim_01_puresky, kloppenheim_07_puresky, mud_road_puresky, overcast_soil_puresky, snow_field_puresky, snow_field_2_puresky (tools/g2/env/sky.py) | CC0 |
| g2/assets/env/kit/nature.json 과 nest.json 의 바위·통나무·그루터기 | Poly Haven 모형을 줄여 씀: boulder_01, coast_land_rocks_02, coast_land_rocks_04, dead_tree_trunk, dead_tree_trunk_02, namaqualand_boulder_02, _03, _05, rock_07, rock_09, rock_face_01, rock_face_02, root_cluster_01, tree_stump_01, tree_stump_02 | CC0 |
| g2/assets/env/kit/* (집·다리·철교·진지·벙커·전차·돔 건물·모래주머니), g2/assets/env/veg/* (나무·풀 그림판), g2/assets/env/fx/* (물결) | 직접 만듦 (tools/g2/env/bl/*.py, bag_sim.py, water.py). 간판 글씨는 shared/fonts 의 OFL 글꼴 | 자체 |
| g2/assets/env/fx/g2env_d_smoke_l.webp, g2env_d_smoke_a.webp (부피 있는 연기 기둥 그림판) | 직접 만듦: 연기를 셈으로 구움 (tools/g2/env/g2env_d/bake_smoke.py) | 자체 |
| g2/js/world/kit/kit_g2env_d.js, kit_g2env_d_nest.js (집·철교·들보 다리·선로·화차·급수탑·신호소·굴·해벽·교실 창가·상륙정 뱃머리·배 난간의 모양), g2/js/world/places/{han_river,taedong_river,incheon_wall,daejeon_rail,school_yard,jangsa_beach}.js | 직접 만듦(코드로 그린 모양) | 자체 |
| g2/assets/env/veg/g2env_e_spring_* (산벚·진달래·개나리·신갈나무·낙엽송·오리나무·그을린 나무 그림판), g2/js/world/kit/kit_g2env_e.js, g2/js/world/places/{mountain_ridge,road_pass,valley_night,spring_hills,rain_front}.js | 직접 만듦 (tools/g2/env/g2env_e/trees_e.py, 블렌더로 구움). 땅·겉면·하늘·바위 무늬는 위 g2env 묶음을 함께 씀 | 자체 |
| g2/assets/env/sky/g2env_f_gold.jpg, g2env_f_clear.jpg (정전 날의 노을과 달밤 하늘) | Poly Haven HDRI: evening_road_01_puresky. 색과 밝기를 고치고 지평선 위만 잘라 씀 (tools/g2/env/g2env_f/skies.py) | CC0 1.0 |
| g2/assets/env/veg/g2env_f_people_* (피란민 그림판 267장) | 직접 만듦: 옷·짐·소달구지·썰매는 코드로 짠 모양(tools/g2/env/g2env_f/people_card.py). 몸과 걸음은 아래 tools/human 의 것(MakeHuman/MPFB2 기본 몸) | 자체, 몸은 CC0 1.0 |
| g2/assets/env/veg/g2env_f_trees_w_*, g2env_f_flowers_* (겨울 나무·갈대·여름 들꽃 그림판), g2/assets/env/ground/g2env_f_* (금 간 얼음, 밟히지 않은 눈), g2/js/world/kit/kit_g2env_f*.js (기중기·화물선·역·부두·얼음덩이·등잔·연기 기둥), g2/js/world/places/{snow_village,quiet_front,hungnam_port,frozen_han}.js | 직접 만듦 (tools/g2/env/g2env_f/*.py). 나머지 땅·겉면·하늘 무늬는 위 g2env 묶음을 함께 씀 | 자체 |
| g2/assets/env/veg/g2env_c_woods_a.webp, g2env_c_woods_n.jpg, g2env_c_index.json (소나무·참나무·미루나무·떨기나무·풀밭 그림판), g2/js/world/kit/kit_g2env_c.js | Poly Haven 스캔 모형을 빛과 그늘까지 구워 납작한 그림으로 만듦(tools/g2/env/g2env_c/woods.py): tree_small_02, island_tree_01, island_tree_02, pine_sapling_medium, searsia_lucida, shrub_02, shrub_03, grass_medium_01, grass_medium_02, fern_02, nettle_plant, periwinkle_plant. 색은 우리 산천의 철에 맞게 고침. 잎 진 나무(tools/g2/env/g2env_c/bare.py)와 겨울 버드나무(g2env_c_willow_a.webp, g2env_c_willow_n.jpg, willow.py)는 직접 그린 것 | CC0 1.0 (직접 그린 것은 우리 것) |
| g2/assets/env/fx/g2env_b_smoke_a.webp, g2env_b_smoke_l.webp, g2env_b_smoke.json, g2env_b_puff.webp (뭉게 연기 기둥과 연기 잔결 무늬) | 직접 만듦: 연기를 부피로 셈해 구움 (tools/g2/env/g2env_b/smoke.py, smoke_pack.py, puff.py) | 자체 |
| g2/assets/env/ground/g2env_b_macro.webp (먼 땅의 풀·맨흙·돌 큰 결) | Poly Haven: aerial_grass_rock. 밝기와 높이만 뽑아 세 칸에 나눠 담음 (tools/g2/env/g2env_b/macro.py) | CC0 1.0 |
| g2/assets/env/veg/g2env_b_rows_* (벼 줄·갈대·억새·들풀 띠), g2env_b_willow_* (잎이 있는 수양버들) | 직접 만듦: 잎·이삭·가지를 코드로 그림(tools/g2/env/g2env_b/rows.py, willow.py). 벼 포기 일부는 위 grass_a 그림판에서 옮김 | 자체(벼 포기는 grass_a 와 같음) |
| g2/js/world/kit/kit_g2env_b.js (땅 결·물길·연기·하늘·덮은 천·먼 들·벼 도구) | 직접 만듦 | 자체 |
| g3/assets/env/* (「무명」 무대와 마을의 부품·무늬·먼 산·잎·자국), g3/js/world/{kit,paint,mesh,pieces,looks,folk,dry_valley,refugee_road,river_town,frozen_lake,burnt_ridge}.js, g3/js/village3d.js | 직접 만듦: 붓질과 그늘을 셈으로 그림 (tools/g3/env/*.py, brush.c, trace.c). 바깥 그림이나 모형을 쓰지 않음 | 자체 |
| 위 무대의 간판·표지판·깃발 글씨(signs.webp) | shared/fonts 의 글꼴로 새김 | 글꼴은 OFL 1.1 |
| g2/assets/vehicles/*.json, art/vehicles/*.glb, g2/js/vehicles.js, tools/vehicles/* (전차·트럭·지프·포·기관차와 화차·배·비행기 31종과 불탄 모습) | 직접 만듦: 공개된 제원(길이·너비·높이·바퀴 지름)을 보고 코드로 모양을 만들고(tools/vehicles/models/*.py), 무늬·녹·먼지·빛 가림도 코드로 칠함. 남의 모형·사진·도면을 넣지 않음. 부대 번호와 글씨는 shared 의 글꼴(블랙한산스·도현·본고딕)로 새김 | 자체 제작. 글꼴은 OFL 1.1 |
| g1/assets/{vehicles,props,fx,ground,icons,map}/* , g1/js/atlas.js, tools/g1/world/* (탈것·소품·효과·땅·아이콘·전황 지도 조각·제목 배경) | 직접 만듦: 모양은 파이썬 코드로 짠 입체, 효과는 자체 입자 모의실험. 나라 깃발은 shared/nations.js 의 국기 그림을 도트로 옮김 | 자체 |
| g2/assets/chars/kit/* 의 얼굴 14종과 머리카락 (index.json, 묶음, kit_c·n·o 그림) | MakeHuman/MPFB2 기본 몸(hm08)의 얼굴 모양과 변형 자료를 섞어 지어낸 얼굴. 살빛·눈썹·눈·수염·주름은 코드로 직접 그림(tools/g2/kit/heads.py). MPFB2 의 부위 표시 그림(입술·눈꺼풀·귀 따위)은 칠할 자리를 찾는 데만 씀. 실제 인물의 사진이나 얼굴은 쓰지 않음 | CC0 |
| g2/assets/chars/kit/* 의 철모·모자·장구·3인칭 총과 도구, g2/js/chars_kit.js, tools/g2/kit/* | 직접 만듦: 공개된 제원을 보고 코드로 짠 모양과 코드로 그린 무늬(tools/g2/kit/{core,atlas,gear,weapons,build}.py). 의무병 표시는 '의' 글자이고 적십자는 쓰지 않음 | 자체 |
| tools/human/*, art/human/*, shared/human_view.html (게임 셋이 함께 쓰는 사람 몸·얼굴·뼈대·살 붙이기) | MakeHuman/MPFB2 기본 몸(hm08)과 변형·뼈대·무게 자료(makehumancommunity.org). 몸 아홉은 그 자료를 섞어 지어낸 사람 | CC0 1.0 |
| tools/human/dress.py 의 옷 아홉 벌(전투복·야전 상의·파카·누비옷·여름 군복·학생복·바지저고리·치마저고리)과 천 그림 | 직접 만듦: 옷본, 천 흔들기 계산, 주름·주머니·솔기 그림을 모두 코드로 만듦 | 직접 만듦 |
| tools/human/clips*.py 의 동작 119개 | 직접 만듦(열쇠 자세와 역운동학). | 직접 만듦 |
| tools/human/clips_kk.py 의 동작 10개(삽질·곡괭이질·도끼질·망치질·톱질·작업·살금살금·줍기·뒷걸음·일어서기, art/human/kaykit.npz) | KayKit Character Animations 1.1 (Kay Lousberg, www.kaylousberg.com)을 우리 뼈대로 옮기고 발·손을 다시 맞춤 | CC0 1.0 |
| g3/assets/chars/{hero,ally,boss}/*, g3/js/chars.js, g3/js/chars/{core,actor,defs,viewer}.js (검객 무명, 한국인 동료 다섯, 우두머리) | 모양·칠·재질·흔들림 계산을 코드로 직접 만듦(tools/g3/chars/*.py). 손 모양과 몸 치수는 위 tools/human 의 몸에서 가져옴. 완장 글자는 Noto Sans KR. 일곱 사람 모두 지어낸 인물이며 실제 인물의 사진이나 얼굴은 쓰지 않음 | 자체. 손 모양은 CC0 1.0, 글꼴은 SIL OFL 1.1 |
| g3/assets/chars/clips_{hero,ally,nurse}.json | 위 tools/human 의 동작을 배우용 묶음으로 옮겨 담음(tools/g3/chars/clipx.py) | 위 동작과 같음 |
| g3/assets/chars/muin/*, g3/assets/chars/clips_muin.json (주인공 무인) | 의뢰인이 보내 준 설정화를 보고 모양·칠·재질·동작을 코드로 직접 만듦(art/muin_body, art/muin_moves). 지어낸 인물 | 설정화는 의뢰인, 나머지는 자체 |
| g3/assets/ui/muin/* (무인의 화면 그림) | front·man·tiger·fire·calm·shout 와 gear·skills 의 일부는 의뢰인이 보내 준 설정화에서 오려 다듬음. 나머지(배경, 책, 무늬, 움직이는 미리 보기)는 코드로 그리거나 게임 화면에서 찍음(art/muin_ui) | 설정화는 의뢰인, 나머지는 자체 |
| g3/assets/fx/spirits/* (백호·청룡·주작·현무) | 모양·무늬·움직임을 코드로 직접 만듦(art/sp_tiger, sp_dragon, sp_bird, sp_turtle) | 자체 |
| g2/assets/chars/body/* 의 옷 입은 몸 아홉 벌, g2/js/chars.js, g2/js/chars/*, g2/chars.html (2안의 모든 사람) | 몸과 손은 위 tools/human 의 몸(MakeHuman/MPFB2 기본 몸)에서, 옷은 위 tools/human/dress.py 의 옷에서 구움. 삼각형 줄이기·천 주름 다듬기·얼룩 지우기·그늘은 코드로 직접 함(tools/g2/chars/bake_body.py). 사람마다 다른 색·먼지·진흙·눈, 눈 깜박임, 장갑은 셰이더로 그림 | 자체. 몸은 CC0 1.0 |
| g2/assets/chars/anims_man.json, anims_man_civ.json (2안의 동작 74개) | 위 tools/human 의 동작을 담음(tools/g2/chars/pack.py). 삽질과 작업 두 동작은 KayKit Character Animations 1.1 (Kay Lousberg)에서 옮긴 것 | 자체, 두 동작은 CC0 1.0 |
| g3/assets/chars/crowd/*, g3/js/chars_crowd.js, tools/g3/crowd/* (3안의 군중 39가지: 북한군·중공군·국군·학도병·유엔군·피란민·지게꾼) | 모양·옷·모자·장비·총·얼굴·천 그림을 모두 코드로 직접 만듦(kit·parts·gear·wear·fam·paint.py). 뼈대와 머리·손의 치수는 위 tools/human 의 몸(MakeHuman/MPFB2 기본 몸)에서, 동작은 위 tools/human/clips*.py 의 직접 만든 것에서 가져오고 돌격·날기·맞기·눕기 등 열한 가지는 새로 만듦(clips_crowd.py). KayKit 동작은 쓰지 않음. 완장의 '의' 자도 획으로 그려 글꼴을 쓰지 않음. 얼굴은 모두 지어낸 것이며 실제 인물의 사진이나 얼굴은 쓰지 않음 | 자체, 몸 치수는 CC0 1.0 |
