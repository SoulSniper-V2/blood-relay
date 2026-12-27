"""37 vials, one per real test in Blood's color package. blender -b -P scene.py -- <mode> [frames] """
import bpy,math,json,sys,os,random
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; HERE=os.path.dirname(os.path.abspath(__file__))
OUT=A[1]; FR=[int(x) for x in A[2].split(',')] if len(A)>2 else None
S=bpy.context.scene; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
names=json.load(open(HERE+'/tests.json')); T=json.load(open(HERE+'/timeline.json'))
S.render.engine='CYCLES'; S.cycles.samples=int(T['samples']); S.cycles.use_denoising=True; S.cycles.max_bounces=8; S.cycles.transparent_max_bounces=64; S.cycles.transmission_bounces=8; S.cycles.caustics_refractive=False; S.cycles.caustics_reflective=False
if sys.platform=='darwin':
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=d.type=='METAL'
    S.cycles.device='GPU'
S.render.resolution_x,S.render.resolution_y=T['res']; S.render.resolution_percentage=T.get('pct',100); S.render.fps=30
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - High Contrast'; S.render.use_persistent_data=True
def mat(n,c,r=.5,m=0,t=0,ior=1.45,coat=0,ss=0):
    M=bpy.data.materials.new(n); M.use_nodes=True; b=M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    b.inputs['Transmission Weight'].default_value=t; b.inputs['IOR'].default_value=ior; b.inputs['Coat Weight'].default_value=coat; b.inputs['Subsurface Weight'].default_value=ss
    return M
bone=mat('bone',(.80,.77,.72),.6); rackm=mat('rack',(.86,.84,.80),.38,coat=.25); glass=mat('glass',(1,1,1),.02,t=1,ior=1.3)
blood=mat('blood',(.23,.002,.008),.14,coat=.4); dead=mat('dead',(.012,.006,.007),.25,coat=.6); cap=mat('cap',(.42,.006,.014),.38); capd=mat('capdead',(.02,.018,.018),.45); paper=mat('paper',(.93,.92,.89),.7)
def lathe(n,prof,m,seg=48,smooth=True):
    v=[];f=[]
    for r,z in prof:
        for k in range(seg): a=2*math.pi*k/seg; v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(len(prof)-1):
        for k in range(seg): q=(k+1)%seg; f.append((i*seg+k,i*seg+q,(i+1)*seg+q,(i+1)*seg+k))
    f.append(tuple(range(seg))[::-1]); f.append(tuple((len(prof)-1)*seg+k for k in range(seg)))
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(m)
    for p in me.polygons: p.use_smooth=smooth and len(p.vertices)==4
    return me
R=.30; H=2.9
dome=lambda r,z0:[(r*math.sin(a),z0-r*math.cos(a)) for a in [math.pi/2*k/10 for k in range(1,11)]]
tube=lathe('tube',dome(R,R)+[(R,H)],glass)
liq=lathe('liq',[(x,z-R) for x,z in dome(R-.045,R)]+[(R-.045,1.0),(R-.075,1.012),(.001,1.0)],blood)
capm=lathe('cap',[(R+.03,H-.22),(R+.07,H-.18),(R+.07,H+.30),(R+.03,H+.36),(R-.08,H+.36),(R-.10,H+.31),(.001,H+.31)],cap)
def lab(i,name):
    # the label is the test's real name, wrapped around the glass
    seg=20; a0,a1=-1.15,1.15; r=R+.004; z0,z1=.75,1.95; v=[];uv=[];f=[]
    for k in range(seg+1):
        a=a0+(a1-a0)*k/seg
        for j,z in enumerate((z0,z1)): v.append((r*math.sin(a),-r*math.cos(a),z)); uv.append((k/seg,j))
    for k in range(seg): f.append((2*k,2*k+2,2*k+3,2*k+1))
    me=bpy.data.meshes.new('lab%d'%i); me.from_pydata(v,[],f); ul=me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth=True
        for li in p.loop_indices: ul.data[li].uv=uv[me.loops[li].vertex_index]
    M=mat('lab%d'%i,(1,1,1),.65); n=M.node_tree; t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{HERE}/labels/{i:02d}.png'); n.links.new(t.outputs[0],n.nodes['Principled BSDF'].inputs['Base Color']); me.materials.append(M); return me
def obj(me,par=None,loc=(0,0,0)):
    o=bpy.data.objects.new(me.name,me); S.collection.objects.link(o); o.parent=par; o.location=loc; return o
# thin clear glass: see-through straight on, reflective at the edges, so the blood stays red
g=glass.node_tree; g.nodes.clear(); o=g.nodes.new('ShaderNodeOutputMaterial'); mx=g.nodes.new('ShaderNodeMixShader'); tr=g.nodes.new('ShaderNodeBsdfTransparent'); gl=g.nodes.new('ShaderNodeBsdfGlossy'); fr=g.nodes.new('ShaderNodeLayerWeight')
tr.inputs[0].default_value=(.90,.925,.925,1); gl.inputs['Roughness'].default_value=.03; fr.inputs['Blend'].default_value=.38
geo=g.nodes.new('ShaderNodeNewGeometry'); ma=g.nodes.new('ShaderNodeMath'); ma.operation='MULTIPLY'; sb=g.nodes.new('ShaderNodeMath'); sb.operation='SUBTRACT'; sb.inputs[0].default_value=1; g.links.new(geo.outputs['Backfacing'],sb.inputs[1]); g.links.new(fr.outputs['Fresnel'],ma.inputs[0]); g.links.new(sb.outputs[0],ma.inputs[1]); g.links.new(ma.outputs[0],mx.inputs[0]); g.links.new(tr.outputs[0],mx.inputs[1]); g.links.new(gl.outputs[0],mx.inputs[2]); g.links.new(mx.outputs[0],o.inputs[0])
b=blood.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(.75,.006,.02,1); b.inputs['Emission Strength'].default_value=.035
rows=[13,12,12]; PX=.92; PY=1.15; pos=[]
for r,n in enumerate(rows):
    for c in range(n): pos.append(((c-(n-1)/2)*PX,(r)*PY))
V=[]
for i,(x,y) in enumerate(pos):
    e=bpy.data.objects.new('v%d'%i,None); S.collection.objects.link(e); e.location=(x,y,0)
    e.rotation_euler.z=random.Random(i*7).uniform(-.12,.12)
    q=obj(liq.copy(),e,(0,0,R)); obj(tube,e); k=obj(capm.copy(),e); obj(lab(i,names[i]),e); V.append((e,q,k))
def box(x,y,z,sx,sy,sz,m,bev=.05):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z)); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m)
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; bpy.ops.object.shade_smooth(); return o
W=13*PX+.5; D=3*PY+.35; Y=PY
base=box(0,Y,-.16,W,D,.34,rackm); shelf=box(0,Y,.52,W,D,.13,rackm,.03)
for x,y in pos:
    bpy.ops.mesh.primitive_cylinder_add(radius=R+.05,depth=1,vertices=40,location=(x,y,.52)); h=bpy.context.object; h.hide_render=True; h.display_type='WIRE'
    m=shelf.modifiers.new('h','BOOLEAN'); m.object=h; m.operation='DIFFERENCE'; m.solver='EXACT'
for sx in (-1,1): box(sx*(W/2-.12),Y,.18,.16,D-.12,.56,rackm,.02)
prof=[(-60,0),(7,0)]+[(7+7*math.sin(a),7-7*math.cos(a)) for a in [math.pi/2*k/24 for k in range(1,25)]]+[(14,60)]
me=bpy.data.meshes.new('cyc'); me.from_pydata([(x,y,z-.33) for y,z in prof for x in (-80,80)],[],[(2*k,2*k+1,2*k+3,2*k+2) for k in range(len(prof)-1)]); me.materials.append(bone)
for p_ in me.polygons: p_.use_smooth=True
obj(me)
def area(loc,tgt,size,e,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size; l.color=col
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-7,-3,9),(0,1,1),5,1150,(1,.95,.88)); area((8,5,6),(0,1,1),4,620,(.86,.92,1)); area((0,8,5.5),(0,0,1.5),9,380,(1,1,1),3); area((0,2,16),(0,13,5),14,2600,(1,.96,.92))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.80,.78,.75,1); w.node_tree.nodes['Background'].inputs[1].default_value=.42
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; cam.sensor_width=36; cam.dof.use_dof=True
ease=lambda t:0 if t<=0 else 1 if t>=1 else (4*t**3 if t<.5 else 1-(-2*t+2)**3/2)
out=lambda t:0 if t<=0 else 1 if t>=1 else 1-(1-t)**4
def lerp(a,b,t): return a+(b-a)*t
def camat(f):
    K=T['cam']
    for a,b in zip(K,K[1:]):
        if f<=b['f']:
            t=ease((f-a['f'])/max(1,b['f']-a['f'])); return {k:([lerp(x,y,t) for x,y in zip(a[k],b[k])] if isinstance(a[k],list) else lerp(a[k],b[k],t)) for k in ('loc','at','lens','fs')}
    return K[-1]
FULL=2.12
def frame(f):
    S.frame_set(f); c=camat(f); d=f*.0009
    L=Vector(c['loc'])+Vector((math.sin(d*7)*.05,0,math.cos(d*5)*.03)); at=Vector(c['at']); co.location=L; co.rotation_euler=(at-L).to_track_quat('-Z','Y').to_euler(); cam.lens=c['lens']; cam.dof.focus_distance=(at-L).length; cam.dof.aperture_fstop=c['fs']
    for i,(e,q,k) in enumerate(V):
        lift=0; lev=FULL; bad=False
        for run in T['runs']:
            ids=run['ids'] if run['ids']!='all' else range(37)
            if i not in ids: continue
            n=list(ids).index(i); s=run['f']+(run['stagger']*(pos[i][0]/PX+6.5) if run['ids']=='all' else run['stagger']*n)
            u=f-s; hold=run['down']
            if u>0:
                lift=max(lift,run['lift']*out(u/9)*(1-ease((u-hold)/10)))
                if run.get('settle') is not None and f>=run['settle']: pass
                dr=ease((u-6)/run['drain']); rf=out((u-6-run['drain'])/run['fill']); lev=FULL*(1-dr) if rf<=0 else FULL*rf
                if i in run.get('fail',[]) and u>6+run['drain']: bad=True
            if run.get('keep') and i in run.get('fail',[]) and u>0: lift=run['lift']*out(u/9)
            if run.get('clear') and f>=run['clear']: bad=False; 
        e.location.z=lift; q.hide_render=lev<.02
        me=q.data; z0=me.get('z0') or [v.co.z for v in me.vertices]; me['z0']=z0 if not me.get('z0') else me['z0']
        for v,z in zip(me.vertices,z0): v.co.z=z*lev if z>0 else z
        me.update()
        q.data.materials[0]=dead if bad else blood; k.data.materials[0]=capd if bad else cap
frames=FR if A[0]=='still' else range(FR[0],FR[1])
os.makedirs(OUT,exist_ok=True); S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=93
for f in frames:
    p=f'{OUT}/{f:04d}.jpg'
    if A[0]!='still' and os.path.exists(p): continue
    frame(f); S.render.filepath=p; bpy.ops.render.render(write_still=True)
