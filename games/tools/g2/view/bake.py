# 부품들을 한 장의 UV 로 묶고, 눌림·모서리·둥근 법선을 굽는다. 결과: mesh.npz(삼각형), maps.npz
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
def join_pack(out_res=2048,margin=.0022,aspect=1.0,rotate=True):
    """lens 를 뺀 모든 부품을 합쳐 한 물체로. 면마다 part 번호, node 이름을 남긴다."""
    ps=[o for o in PARTS]; info=[]
    for i,o in enumerate(ps):
        finish_part(o); me=o.data; at=me.attributes.new('part','INT','FACE'); at.data.foreach_set('value',np.full(len(me.polygons),i,np.int32)); info.append(dict(name=o.name,mat=o['mat'],node=o['node'],face=o.get('face',0),apart=o.get('apart',0)))
    for o in bpy.context.scene.objects: o.select_set(o in ps)
    bpy.context.view_layer.objects.active=ps[0]; bpy.ops.object.join(); ob=bpy.context.view_layer.objects.active
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=rotate,rotate_method='CARDINAL',scale=True,margin_method='FRACTION',margin=margin,shape_method='CONCAVE',merge_overlap=False)
    bpy.ops.object.mode_set(mode='OBJECT'); return ob,info
def arrays(ob):
    me=ob.data; me.calc_loop_triangles(); T=len(me.loop_triangles); li=np.empty(T*3,np.int32); me.loop_triangles.foreach_get('loops',li); pi=np.empty(T,np.int32); me.loop_triangles.foreach_get('polygon_index',pi)
    vi=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    nr=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',nr); nr=nr.reshape(-1,3); part=np.empty(len(me.polygons),np.int32); me.attributes['part'].data.foreach_get('value',part)
    li=li.reshape(-1,3); return dict(uv=uv[li],p=co[vi[li]],n=nr[li],part=part[pi],vid=vi[li],lid=li)
def _img(name,res,h=None):
    im=bpy.data.images.new(name,res,h or res,alpha=False,float_buffer=True); im.colorspace_settings.name='Non-Color'; return im
def _px(im): a=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1],im.size[0],4)[::-1,:,:3].copy()
def cycles_maps(ob,res_n=2048,res_ao=1024,spp_n=12,spp_ao=48,bevel=.00055,wide=.10,fine=.006,edge=.0016,which=('n','ao')):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.render.threads_mode='FIXED'; s.render.threads=2; s.cycles.use_denoising=False; s.render.bake.use_selected_to_active=False; s.render.bake.margin=8
    for o in s.objects: o.select_set(o is ob)
    bpy.context.view_layer.objects.active=ob; out={}
    m=bpy.data.materials.new('bk'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear(); mo=N.new('ShaderNodeOutputMaterial'); im=N.new('ShaderNodeTexImage'); ob.data.materials.clear(); ob.data.materials.append(m); ob.data.polygons.foreach_set('material_index',np.zeros(len(ob.data.polygons),np.int32))
    if 'n' in which:
        b=N.new('ShaderNodeBsdfDiffuse'); bv=N.new('ShaderNodeBevel'); bv.samples=8; bv.inputs['Radius'].default_value=bevel; L.new(bv.outputs[0],b.inputs['Normal']); L.new(b.outputs[0],mo.inputs[0]); im.image=_img('n',res_n); N.active=im; s.cycles.samples=spp_n
        bpy.ops.object.bake(type='NORMAL',normal_space='TANGENT',use_clear=True,margin=8); a=_px(im.image)*2-1; out['n']=a
    if 'ao' in which:
        em=N.new('ShaderNodeEmission'); cb=N.new('ShaderNodeCombineColor'); K=[]
        for d,ins in ((wide,False),(fine,False),(edge,True)):
            a=N.new('ShaderNodeAmbientOcclusion'); a.samples=4; a.inside=ins; a.inputs['Distance'].default_value=d; K.append(a)
        for i,a in enumerate(K): L.new(a.outputs['AO'],cb.inputs[i])
        L.new(cb.outputs[0],em.inputs[0]); L.new(em.outputs[0],mo.inputs[0]); im.image=_img('ao',res_ao); N.active=im; s.cycles.samples=spp_ao; bpy.ops.object.bake(type='EMIT',use_clear=True,margin=8); out['ao']=_px(im.image)
    return out
def export_glb(ob,info,path,origin=None,pivots=None):
    """node 별로 나눠 GLB 로. 재질 없음(게임에서 입힌다)."""
    me=ob.data; part=np.empty(len(me.polygons),np.int32); me.attributes['part'].data.foreach_get('value',part); nodes=sorted({i['node'] for i in info}); s=bpy.context.scene; made=[]; ob.name='_joined'; ob.data.name='_joined'
    for n in nodes:
        keep={k for k,i in enumerate(info) if i['node']==n}; o=ob.copy(); o.data=ob.data.copy(); s.collection.objects.link(o); bm=bmesh.new(); bm.from_mesh(o.data); lay=bm.faces.layers.int['part']; bmesh.ops.delete(bm,geom=[f for f in bm.faces if f[lay] not in keep],context='FACES'); bm.to_mesh(o.data); bm.free(); o.name=n; o.data.name=n; o.data.materials.clear()
        for at in [a.name for a in o.data.attributes if a.name in('part',)]: o.data.attributes.remove(o.data.attributes[at])
        if pivots and n in pivots: pv=Vector(pivots[n]); o.data.transform(Matrix.Translation(-pv)); o.location=pv
        made.append(o)
    for o in s.objects: o.select_set(o in made)
    bpy.context.view_layer.objects.active=made[0]
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_yup=True,export_apply=False,export_materials='NONE',export_normals=True,export_texcoords=True,export_animations=False,export_attributes=False,export_extras=False)
    for o in made: bpy.data.objects.remove(o)
