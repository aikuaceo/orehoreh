# status.py — spec/status/vehicles.md 의 "나온 것" 표와 자리 이름을 실제로 내보낸 파일에서 읽어 채운다: python3 -I status.py <틀 파일> <한계 글 파일>
import json, glob, os, struct, base64, sys, time
G = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = G + '/g2/assets/vehicles/'
KO = dict(t34='T-34/85', su76='SU-76', zis_truck='ZIS-5 트럭', fuel_truck='기름통 실은 ZIS-5', gaz_jeep='GAZ-67 지프', m72_sidecar='M-72 사이드카', zis3_gun='ZIS-3 76mm 포', m4a3e8='M4A3E8', m24='M24', m26='M26', m46='M46', jeep='윌리스 지프', gmc_truck='GMC CCKW 6x6', m16_quad='M16 네 총신 .50 반궤도차', how105='105mm 곡사포', mika_loco='미카 증기 기관차와 탄수차', box_car='지붕 화차', flat_car='무개 화차', lst='LST', freighter='빅토리형 화물선', landing_craft='상륙정 LCVP', fishing_boat='나룻배', raft='뗏목', motor_boat='통통배', pc701='백두산함 PC-701', enemy_steamer='무장 수송선', f51='F-51D(한국 공군)', f4u='F4U-4', c47='C-47', c119='C-119', l5='L-5', h13='H-13')
rows, seats, tot, have = [], [], 0, []
for i in KO:
    f = D + i + '.json'
    if not os.path.exists(f): continue
    have.append(i); b = base64.b64decode(json.load(open(f))['b64']); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); X = next((q['extras'] for q in j['nodes'] if 'seats' in q.get('extras', {})), {}); tot += os.path.getsize(f)
    tri = [j['accessors'][p['indices']]['count'] // 3 for m in j['meshes'] for p in m['primitives'][:1]][:3] if j.get('meshes') else []
    rows.append(f"| `{i}` | {KO[i]} | {os.path.getsize(f) // 1024} | {' · '.join(dict.fromkeys(z['name'] for z in X.get('zones', [])))} |")
    s = [q['name'] for q in X.get('seats', [])]
    if s or X.get('sockets'): seats.append(f"- `{i}`: {' '.join(s) or '(자리 없음)'} · 소켓 {' '.join(X.get('sockets', {}))}")
miss = [i for i in KO if i not in have]
ready = f"## 나온 것 {len(have)}종, 모두 {tot / 1048576:.1f} MB ({time.strftime('%H:%M', time.gmtime())} UTC)\n| id | 이름 | KB | 맞는 구역 |\n|---|---|---|---|\n" + '\n'.join(rows) + ('\n\n아직 없는 것: ' + ' '.join(miss) if miss else '\n\n`VEHICLE_IDS` 의 모든 이름이 있습니다.')
t = open(sys.argv[1]).read().replace('@@READY@@', ready).replace('@@SEATS@@', '\n'.join(seats)).replace('@@LIMITS@@', open(sys.argv[2]).read()); open(G + '/spec/status/vehicles.md', 'w').write(t); print(len(have), '종', round(tot / 1048576, 2), 'MB, 없는 것:', miss)
