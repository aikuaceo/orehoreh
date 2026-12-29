# 부품을 재질 색만 입혀 빨리 그려 본다: python -I preview.py <모듈> <변형> <출력.png> [az el scale cx cy cz] [res]
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *; import importlib
a=sys.argv[1:]; mod=importlib.import_module(a[0]); mod.build(a[1]) if a[1]!='-' else mod.build()
for o in PARTS: finish_part(o)
n={}
for o in PARTS: n[o['node']]=n.get(o['node'],0)+tris(o)
print(n,sum(n.values()))
C=dict(walnut=(.16,.07,.03),park=(.07,.072,.07),blue=(.025,.028,.035),bright=(.30,.30,.31),brass=(.55,.38,.15),leather=(.18,.08,.035),canvas=(.20,.19,.11),rubber=(.02,.02,.02),iron=(.10,.10,.10),paint=(.10,.12,.06),lens=(.02,.03,.10),cloth=(.6,.6,.58),black=(.01,.01,.01),olive=(.10,.11,.05),wood2=(.3,.2,.1),felt=(.2,.2,.12))
R=dict(walnut=.42,park=.5,blue=.3,bright=.28,brass=.3,rubber=.7,lens=.05); Mt={}
for m in C:
    x=bpy.data.materials.new(m); x.use_nodes=True; b=x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*C[m],1); b.inputs['Roughness'].default_value=R.get(m,.7); b.inputs['Metallic'].default_value=1. if m in('park','blue','bright','brass','iron') else 0.
    if m!='lens':
        bv=x.node_tree.nodes.new('ShaderNodeBevel'); bv.inputs['Radius'].default_value=.0005; bv.samples=4; x.node_tree.links.new(bv.outputs[0],b.inputs['Normal'])
    Mt[m]=x
for o in PARTS: o.data.materials.clear(); o.data.materials.append(Mt[o['mat']])
v=a[3:]; views=[]; res=int(os.environ.get('RES','1100'))
while len(v)>=6: views.append([float(x) for x in v[:6]]); v=v[6:]
if not views: views=[[-60,25,1.2,0,.22,-.03]]
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=int(os.environ.get('SPP','20')); s.cycles.use_denoising=True; s.render.threads_mode='FIXED'; s.render.threads=2; s.cycles.max_bounces=3
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; tc=w.node_tree.nodes.new('ShaderNodeTexCoord'); gr=w.node_tree.nodes.new('ShaderNodeValToRGB'); sp=w.node_tree.nodes.new('ShaderNodeSeparateXYZ'); L=w.node_tree.links
L.new(tc.outputs['Generated'],sp.inputs[0]); mp=w.node_tree.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-1; L.new(sp.outputs[2],mp.inputs[0]); L.new(mp.outputs[0],gr.inputs[0]); L.new(gr.outputs[0],bg.inputs[0])
e=gr.color_ramp.elements; e[0].position=.45; e[0].color=(.07,.065,.055,1); e[1].position=.55; e[1].color=(.55,.6,.66,1); e.new(1.0).color=(.95,1,1.08,1); bg.inputs[1].default_value=.9
l=bpy.data.lights.new('l','SUN'); l.energy=3.0; l.angle=.03; lo=bpy.data.objects.new('l',l); lo.rotation_euler=(math.radians(48),0,math.radians(-70)); s.collection.objects.link(lo)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; cam.clip_start=.01
s.view_settings.view_transform='AgX'; s.render.resolution_x=res; s.render.resolution_y=int(res*float(os.environ.get('ASP','.55')))
for i,(az,el,sc,x,y,z) in enumerate(views):
    cam.type='ORTHO'; cam.ortho_scale=sc; A,E=math.radians(az),math.radians(el); d=Vector((math.cos(E)*math.sin(A),-math.cos(E)*math.cos(A),math.sin(E))); co.location=Vector((x,y,z))+d*2; co.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    s.render.filepath=a[2] if len(views)==1 else a[2].replace('.png','_%d.png'%i); bpy.ops.render.render(write_still=True)
