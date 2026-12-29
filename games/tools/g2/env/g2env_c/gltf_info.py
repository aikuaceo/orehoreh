import json,sys,os
S='/work/ph/'
for m in sys.argv[1:]:
    J=json.load(open(f'{S}{m}/{m}.gltf')); A=J['accessors']; print('==',m,'nodes',len(J['nodes']))
    mt=[(q['name'],q.get('alphaMode'),q.get('alphaCutoff'),q.get('pbrMetallicRoughness',{}).get('baseColorTexture',{}).get('index')) for q in J['materials']]; print('  mats',mt); print('  imgs',[i['uri'].split('/')[-1] for i in J['images']])
    for n in J['nodes']:
        if 'mesh' not in n: continue
        M=J['meshes'][n['mesh']]; tr=0; lo=[1e9]*3; hi=[-1e9]*3
        for p in M['primitives']:
            tr+=A[p['indices']]['count']//3; a=A[p['attributes']['POSITION']]
            for i in range(3): lo[i]=min(lo[i],a['min'][i]); hi[i]=max(hi[i],a['max'][i])
        print('  ',n['name'],'tri',tr,'prims',[(p['material'],A[p['indices']]['count']//3) for p in M['primitives']],'size',[round(hi[i]-lo[i],2) for i in range(3)],'T',n.get('translation'),'R',n.get('rotation'),'S',n.get('scale'))
