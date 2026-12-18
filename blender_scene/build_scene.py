"""Build the editable Blender workcell: Blender 4.3+, metres, Z up, operator at -Y."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import workcell as wc
from equipment import Catalog
ASSETS = Path(__file__).resolve().parent / 'assets'

import argparse, json, math, sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ARG=argparse.ArgumentParser()
ARG.add_argument('--output', default='sop_workcell.blend')
ARG.add_argument('--qc', default='scene_spec.json')
ARG.add_argument('--samples', type=int, default=48)
A=ARG.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
catalog = Catalog(ASSETS)
S.name='SOP | Editable workcell'
bpy.data.texts.new('CREDITS.md').write((ASSETS / 'CREDITS.md').read_text(encoding='utf8'))
S.unit_settings.system='METRIC'
S.unit_settings.length_unit='METERS'
S.render.fps=wc.FPS; S.frame_start=1; S.frame_end=wc.CYCLE[-1][0]
S.render.engine='CYCLES'; S.cycles.samples=A.samples; S.cycles.use_denoising=True
S.render.resolution_x=1080; S.render.resolution_y=1440; S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGB'
S.render.film_transparent=False
S.render.threads_mode='FIXED';S.render.threads=7
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.72
S.cycles.max_bounces=7; S.cycles.diffuse_bounces=3; S.cycles.glossy_bounces=4; S.cycles.sample_clamp_indirect=4
S.world=bpy.data.worlds.new('Soft industrial neutral')
S.world.use_nodes=True
bg=S.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(0.15,0.19,0.23,1)
bg.inputs['Strength'].default_value=.27

def collection(name,parent=None,d=None):
    c=bpy.data.collections.new(name)
    (parent or S.collection).children.link(c)
    if d:
        c.asset_mark();c.asset_data.description=d;c.asset_data.author='SOP3D'
    return c

studio=collection('00_Studio');bench=collection('01_Workbench',d='Editable green 3 m bench, extrusions and feet')
fix=collection('02_Fixture',d='Modular two clamps with pivots and locating blocks')
plate=collection('03_Workpiece_11_Independent_Targets',d='Fictional pressed metal, independent P01–P11 and dark distractors')
desk=collection('04_Control_Desk',d='Independent gray desk, laptop, single monitor, inference PC and switch')
mount=collection('05_Physical_Cameras',d='Gantry and side-camera mast')
cable=collection('06_Protected_Cable_Routes',d='Four editable network curves, playroom wiring only')
tools=collection('07_Interchangeable_Tools')
park=collection('08_Alternate_Plate',d='Fictional changeover geometry, hidden by default')
rigs=collection('09_Render_Cameras_and_Anchors')
lx=collection('10_Lighting')
def rgb(c):
    f=lambda x: x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return tuple(f(int(c[i:i+2],16)/255) for i in (0,2,4))
def mat(name,color,metal=0,rough=.43,grain=0, emission=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb(color),1);m.use_nodes=True
    n=m.node_tree.nodes; l=m.node_tree.links; p=n.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*rgb(color),1)
    p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if grain:
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=105 if metal else 47;t.inputs['Detail'].default_value=2.6
        b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=grain;b.inputs['Distance'].default_value=.004 if metal else .006
        l.new(t.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
        r=n.new('ShaderNodeMapRange');r.inputs['To Min'].default_value=max(.07,rough-.12);r.inputs['To Max'].default_value=min(.96,rough+.13)
        l.new(t.outputs['Fac'],r.inputs[0]);l.new(r.outputs[0],p.inputs['Roughness'])
    if emission:
        p.inputs['Emission Color'].default_value=(*rgb(color),1);p.inputs['Emission Strength'].default_value=emission
    return m
steel=mat('Satin brushed alloy','A5B2B9',.72,.30,.12); lightSteel=mat('Machined threaded stainless','DEE7EA',.81,.25,.065)
darkSteel=mat('Dark anodized metal','53616C',.72,.37,.12); carbon=mat('Moulded gunmetal','262D34',.20,.40,.13)
graph=mat('Soft-touch fixture rubber','181C21',.03,.63,.2); yellow=mat('Industrial signal yellow','F5B735',.28,.34,.08)
orange=mat('Toe caps / safety orange','EA6D21',.22,.34,.11);blue=mat('Alternate tool coating','1685C9',.47,.25,.10)
green=mat('Workbench / textured green ESD laminate','285D4B',.05,.47,.17)
edge=mat('Workbench / milled darker edge','26443A',.10,.39,.09)
gray=mat('Console / matte terrazzo gray','727C82',.16,.58,.15)
pad=mat('Inspection optical glass','243743',.45,.21,.015); lensglass=mat('Lens reflector','182C43',.60,.14)
screen=mat('Display charcoal','142F3A',.08,.38,0,.42); ink=mat('Screen clipped teal','6FD8C1',.02,.39,0,1.5)
switchled=mat('Small network indicator','6ADA8A',.06,.41,0,2.0)
floor=mat('Sealed concrete floor','3C464B',.04,.53,.19)
wall=mat('Painted draft wall','333C44',.1,.58,.18)
stripe=mat('Floor tape amber','E8B353',.03,.57,.08)
sill=mat('Matte studio slate','262B32',.05,.58,.07)
def put(o,c,m=None):
    for u in list(o.users_collection):u.objects.unlink(o)
    c.objects.link(o)
    if m is not None and hasattr(o.data,'materials'):o.data.materials.append(m)
    return o
def bevel(o,w,s=3):
    if not w:return o
    mi=o.modifiers.new('Captures chamfer in highlights','BEVEL');mi.width=w;mi.segments=s;mi.limit_method='ANGLE'
    n=o.modifiers.new('Face weighted normal','WEIGHTED_NORMAL');n.keep_sharp=True;n.weight=55
    return o
def mesh(name,vs,fs,c,m=None,w=0):
    d=bpy.data.meshes.new(name+' mesh');d.from_pydata(vs,[],fs);d.update()
    o=bpy.data.objects.new(name,d);c.objects.link(o)
    if m:d.materials.append(m)
    return bevel(o,w)
def box(name,p,d,c,m,w=.007,rot=None):
    a,b,f=(u/2 for u in d)
    o=mesh(name,[(-a,-b,-f),(a,-b,-f),(a,b,-f),(-a,b,-f),(-a,-b,f),(a,-b,f),(a,b,f),(-a,b,f)],
      [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],c,m,min(w,min(d)*.35))
    o.location=p
    if rot:o.rotation_euler=rot
    return o
def cyl(name,p,r,d,c,m,v=48,w=.002):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=p)
    o=bpy.context.object;o.name=name;put(o,c,m)
    if v>8:
        for f in o.data.polygons:
            f.use_smooth=len(f.vertices)==4
    return bevel(o,min(w,d*.25))
def beam(name,a,b,th,c,m,w=.004):
    v=Vector(b)-Vector(a)
    o=box(name,(Vector(a)+Vector(b))/2,(th,th,v.length),c,m,w)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=v.to_track_quat('Z','Y')
    return o
def rod(name,a,b,r,c,m,v=32):
    u=Vector(b)-Vector(a)
    o=cyl(name,(Vector(a)+Vector(b))/2,r,u.length,c,m,v)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=u.to_track_quat('Z','Y')
    return o
def ring(name,p,r,width,h,c,m,n=48):
    vs=[(rad*math.cos(j*math.tau/n),rad*math.sin(j*math.tau/n),z) for rad,z in ((r,-h/2),(r-width,-h/2),(r,h/2),(r-width,h/2)) for j in range(n)]
    f=[]
    for a in range(n):
        b=(a+1)%n
        f.extend([(a,b,2*n+b,2*n+a),(n+b,n+a,3*n+a,3*n+b),(2*n+a,2*n+b,3*n+b,3*n+a),(b,a,n+a,n+b)])
    o=mesh(name,vs,f,c,m,min(.0012,width/3,h/4));o.location=p
    return o
def assign(o,p):
    o.parent=p
    return o
def empty(name,p,c,mode='PLAIN_AXES',size=.1):
    o=bpy.data.objects.new(name,None);c.objects.link(o);o.location=p;o.empty_display_type=mode;o.empty_display_size=size;return o
def curve(name,pts,r,m,c):
    d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=16;d.bevel_resolution=4;d.bevel_depth=r
    # Short tangent handles keep cables on the floor and inside the raceway.
    sp=d.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
    for i,(p,co) in enumerate(zip(sp.bezier_points,pts)):
        p.co=co
        before=Vector(pts[max(0,i-1)])
        after=Vector(pts[min(len(pts)-1,i+1)])
        length=min(.035,(p.co-before).length/3,(after-p.co).length/3)
        tangent=(after-before).normalized()*length
        p.handle_left_type='FREE';p.handle_right_type='FREE'
        p.handle_left=p.co-tangent;p.handle_right=p.co+tangent
    o=bpy.data.objects.new(name,d);c.objects.link(o);d.materials.append(m);return o
def text(name,word,p,sz,c,m,rot=None):
    d=bpy.data.curves.new(name,'FONT');d.body=word;d.size=sz;d.extrude=0;d.align_x='LEFT'
    o=bpy.data.objects.new(name,d);c.objects.link(o);o.location=p
    if rot:o.rotation_euler=rot
    d.materials.append(m);return o
def rect_profile(name,ex,z0,z1,poly,c,m,w):
    N=len(poly)
    f=[tuple(reversed(range(N))),tuple(range(N,2*N))]
    f += [(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
    return mesh(name,[(x+ex[0],y+ex[1],z) for z in (z0,z1) for x,y in poly],f,c,m,w)
def apply_cut(o,cut):
    bpy.context.view_layer.objects.active=o
    a=o.modifiers.new('Machined clearance','BOOLEAN');a.operation='DIFFERENCE';a.solver='EXACT';a.object=cut
    bpy.ops.object.modifier_move_up(modifier=a.name)
    if len(o.modifiers)>2:bpy.ops.object.modifier_move_up(modifier=a.name)
    bpy.ops.object.modifier_apply(modifier=a.name)
    bpy.data.objects.remove(cut,do_unlink=True)
# Staged industrial space, no field imagery and no branded equipment.
box('F31 · insulated concrete slab',(0,0,-.095),(70,55,.18),studio,floor,.028)
box('Backdrop wall',(0,3.04,5.91),(72,.19,12.0),studio,wall,.02)
box('Wall base casting',(0,2.928,.12),(16,.04,.22),studio,sill,.009)
for x in (-5.3,-2.65,0,2.65,5.3):
    box('Vertical wall panel seam',(x,2.928,1.87),(.016,.014,3.42),studio,sill,.003)
box('Rear floor safety line',(0,1.68,-.001),(9.5,.045,.006),studio,stripe,.002)
for i in range(15):
    box('Apron safety marking',(-1.6+i*.23,-1.94,.001),(.117,.045,.005),studio,stripe,.001,(0,0,.26))
scene_panel=box('Steel acoustic wall band',(0,2.923,2.53),(15.65,.038,.14),studio,sill,.008)
# BoltFactory geometry, dimensioned from the contact face downwards.
with bpy.data.libraries.load(str(ASSETS / 'hardware.blend')) as (_, loaded):
    loaded.collections=['Hardware']
hardware=loaded.collections[0].objects
def bolt(name,kind,p,diameter,height,col,material):
    o=hardware[kind].copy()
    o.name=name
    col.objects.link(o)
    lo,hi=[Vector(map(fn,zip(*(v.co for v in o.data.vertices)))) for fn in (min,max)]
    s=diameter/(hi.x-lo.x)
    o.scale=(s,s,height/(hi.z-lo.z))
    o.location=Vector(p)-Vector((0,0,hi.z*o.scale.z))
    if not o.data.materials:o.data.materials.append(material)
    o.material_slots[0].link='OBJECT'
    o.material_slots[0].material=material
    return o

def part(kind, title, center, scale, col, material, rotation=(0,0,0)):
    o=hardware[kind].copy()
    col.objects.link(o)
    o.name=title
    o.location=center
    o.scale=scale
    o.rotation_euler=rotation
    if not o.data.materials:o.data.materials.append(material)
    o.material_slots[0].link='OBJECT'
    o.material_slots[0].material=material
    return o

def rail(title, start, end, width, col, material):
    span=Vector(end)-Vector(start)
    o=part('V-slot',title,Vector(start)+span/2,
           (width/20,span.length/50,width/20),col,material)
    o.rotation_mode='QUATERNION'
    o.rotation_quaternion=Vector((0,1,0)).rotation_difference(span.normalized())
    return o

# Preserve EP08 workbench and independent desk footprints (illustrative dimensions).
def table(name,x,y,w,d,z,tc,m):
    top=box(name+' tabletop',(x,y,z-.029),(w,d,.058),tc,m,.014)
    box(name+' rigid rim',(x,y,z-.061),(w-.024,d-.024,.032),tc,edge if tc==bench else darkSteel,.006)
    for s in (-1,1):
        for v in (-1,1):
            a=x+s*(w/2-.073);b=y+v*(d/2-.079)
            rail(name+' aluminum post',(a,b,.04),(a,b,z-.070),.062,tc,steel)
            for zz in (.19,z-.12):
                box(name+' bracket',(a,b,zz),(.082,.082,.046),tc,darkSteel,.005)
                cyl(name+' flush leg bolt',(a,b,zz+.024),.015,.008,tc,lightSteel,6)
            cyl(name+' anti-vibration foot',(a,b,.019),.051,.036,tc,graph,32)
            cyl(name+' leveling screw',(a,b,.043),.018,.014,tc,lightSteel,24)
        for zz in (.18,z-.11):
            rail(name+' long brace',(x-w/2+.070,y+s*(d/2-.084),zz),(x+w/2-.070,y+s*(d/2-.084),zz),.045,tc,steel)
            rail(name+' side brace',(x+s*(w/2-.028),y-d/2+.095,zz),(x+s*(w/2-.028),y+d/2-.095,zz),.044,tc,steel)
    return top
table('Workcell',0,0,3,1.7,.86,bench,green)
box('Ventilated fixture shelf',(0,.025,.231),(2.80,1.35,.029),bench,darkSteel,.008)
for i in range(5):
    box('Shelf anti-slip rail',(0,-.46+i*.21,.253),(2.64,.019,.012),bench,graph,.004)
for x in (-1.42,1.42):
    box('Side scratch guard',(x,-.844,.795),(.09,.022,.029),bench,darkSteel,.003)
catalog.place('metal_office_desk', desk, (2.552,-.033,.390), (1.34,.745,.780), title='Independent console')
# Camera stand, x 0.15 and x -3.55, matching the EP08 side relative to the worker.
for x in (-1.40,1.40):
    rail('Slotted gantry prime rail',(x,.72,.82),(x,.72,2.36),.066,mount,darkSteel)
    box('Gantry lock shoe',(x,.72,.884),(.15,.17,.047),mount,steel,.009)
    direction=1 if x<0 else -1
    part('Bracket','Camera rail corner',(x+direction*.062,.72,2.285),(.003,)*3,
         mount,steel,(0,math.pi,direction*math.pi/2))
    for a in (-1,1):cyl('Gantry fastening bolt',(x+a*.043,.735,.912),.012,.012,mount,lightSteel,6)
rail('Full-span camera gantry',(-1.46,.72,2.35),(1.46,.72,2.35),.071,mount,darkSteel)
rail('Cantilever to overhead lens',(.15,.72,2.35),(.15,.05,2.35),.051,mount,darkSteel)
box('Lens drop bracket',(.15,.045,2.28),(.047,.09,.11),mount,steel)
def camera_prop(name,pos,axis):
    r=catalog.place('security_camera_02', mount, pos, (.103,.190,.108), title=name+' · body rig')
    r.rotation_mode='QUATERNION'
    r.rotation_quaternion=Vector(axis).to_track_quat('-Y','Z')
    return r
oc=(.15,.06,2.233)
sc=(-3.585,.03,1.916)
camera_prop('CAM 01 · overhead',oc,(0,-.060,-1))
for ang in (0,math.tau/3,math.tau*2/3):
    beam('Side stand protected leg',(-3.61,0,.10),(-3.61+.36*math.cos(ang),.36*math.sin(ang),.034),.037,mount,darkSteel)
rail('CAM02 independent riser',(-3.61,.03,.08),(-3.61,.03,1.87),.046,mount,darkSteel)
box('Mast camera mount',(-3.614,.03,1.874),(.17,.13,.029),mount,steel)
camera_prop('CAM 02 · side',sc,(1,-.08,-.20))
# Fictional workpiece: no original manufacturing CAD. Real through-holes, staggered studs.
off=(0,-.38)
points=[(-1.10,-.24),(-1.02,-.34),(-.70,-.34),(-.62,-.31),(-.20,-.34),(.28,-.33),(.61,-.30),(.92,-.34),(1.10,-.247),(1.10,.219),(1.00,.32),(.67,.34),(.41,.298),(.10,.34),(-.30,.34),(-.58,.30),(-.81,.34),(-1.10,.278)]
wp=rect_profile('Fictional stamped chassis',off,.894,.925,points,plate,steel,.009)
for x,y,r in [(-.56,.006,.134),( .48,.006,.130)]:
    t=cyl('Temporary circular cutter',(x,off[1]+y,.907),r,.12,plate,None,64,0)
    apply_cut(wp,t)
    ring('Brushed edge collar',(x,off[1]+y,.930),r+.014,.015,.014,plate,lightSteel,64)
apply_cut(wp,box('Temporary polygon socket',(.03,-.365,.909),(.267,.16,.14),plate,None,0))
for x,y,ww,dd in [(-.84,-.09,.249,.068),(.866,-.066,.244,.078),(0,-.266,.28,.043),(.12,.26,.19,.037)]:
    box('Pressed reinforcement',(x,off[1]+y,.933),(ww,dd,.025),plate,steel,.010)
for n,x in enumerate((-1.043,1.05)):
    for y in (-.59,-.29):
        cyl('Fixture engagement dowel',(x,y,.933),.012,.024,plate,lightSteel,24)
for x in (-.93,.93):
    for y in (-.65,-.096):
        box('Scaffold locating plinth',(x,y,.88),(.117,.132,.039),fix,darkSteel,.009)
        cyl('End stop',(x,y,.91),.017,.037,fix,orange,24,.004)

O2=[(-.996,.055),(-.83,-.005),(-.34,-.054),(-.245,.115),(.255,.065),(.366,-.168),(.66,.08),(.866,.131),(.958,.042)]
target={}
for i, (name, xyz) in enumerate(wc.TARGETS.items(), 1):
    x, y, z = xyz
    r = empty(name, xyz, plate, size=.025)
    r['semantic_role'] = 'ordered_target'
    r['order'] = i
    target[name] = r
    cyl(name+' welded seat',(x,y,.930),.023,.014,plate,darkSteel)
    cyl(name+' machined silver seat',(x,y,.941),.020,.013,plate,lightSteel)
    bolt(name+' silver hex cap','Hex bolt',(x,y,.976),.030,.031,plate,lightSteel)
for i,(x,y) in enumerate(O2,1):
    y+=off[1];n=f'D{i:02}'
    cyl(n+' dark base',(x,y,.935),.019,.015,plate,carbon,20)
    bolt(n+' dummy screw','Socket cap',(x,y,.970),.026,.033,plate,graph)
for n,x in enumerate((-1.09,1.12),1):
    y=-.163
    box(f'Clamp {n} track bed',(x,y,.889),(.24,.191,.054),fix,darkSteel)
    for d in (-.066,.066):
        bolt('Clamp mounting bolt','Socket cap',(x+d,y,.929),.024,.030,fix,lightSteel)
    box('Clamp tower',(x,y,.965),(.099,.104,.098),fix,carbon)
    p=empty(f'Clamp {n} pivot',(x,y,1.007),fix,size=.035)
    xe=.071 if x<0 else -.071
    assign(box('Toggle link',(xe,0,.024),(.178,.064,.025),fix,steel,.008),p)
    assign(box('Clamp contact shoe',(xe*2,.0,-.040),(.061,.075,.025),fix,graph,.007),p)
    sign=1 if x<0 else -1
    arm=beam('Latch steel lever',(-.038*sign,0,.026),(-.17*sign,-.016,.102),.026,fix,darkSteel,.006);assign(arm,p)
    grip=beam('High-vis guarded handle',(-.13*sign,-.011,.079),(-.207*sign,-.020,.121),.038,fix,orange,.012);assign(grip,p)
    for frame, angle in [(1,0),(90,0),(115,-55 if x<0 else 55),(121,-55 if x<0 else 55)]:
        p.rotation_euler.y=math.radians(angle);p.keyframe_insert(data_path='rotation_euler',frame=frame)
# Optional exchange workpiece design as a separate reusable collection, hidden until needed.
alt=box('Alternate illustrated plate',(0,-.38,.912),(2.17,.558,.044),park,steel,.021)
for x in (-.76,0,.76):
    ring('Alternate round inspection collar',(x,-.375,.949),.116,.028,.042,park,darkSteel,48)
    ring('Alt bright flange',(x,-.375,.971),.105,.018,.018,park,steel,48)
park.hide_render=True; park.hide_viewport=True
# Operator's desk: one inference monitor, notebook, inference case, switch and stool.
desk_x=2.552
box('Inference PC via under-desk trolley',(2.454,.034,.242),(.249,.41,.444),desk,carbon,.022)
box('PC front service face',(2.454,-.174,.257),(.225,.024,.382),desk,graph,.013)
for z in [.158+i*.017 for i in range(12)]:
    box('PC intake grille',(2.454,-.188,z),(.171,.006,.006),desk,darkSteel,.002)
box('PC power indicator',(2.501,-.191,.410),(.035,.004,.008),desk,ink,.002)
box('PC trolley / raised pad',(2.454,.034,.025),(.31,.49,.031),desk,graph)
def console_device(key, center, dimensions):
    root = catalog.place(key, desk, center, dimensions)
    body = root.children[0]
    body.data.materials[0]=carbon
    if key in ('computerScreen','laptop'):
        body.data.materials[1]=screen
        if key=='laptop':
            body.data.materials[2]=darkSteel
        # Place UI on the actual sloped display surface in the imported mesh.
        panel = [face for face in body.data.polygons if face.material_index==1]
        corners = {i for f in panel for i in f.vertices}
        pts = [body.matrix_basis @ body.data.vertices[i].co for i in corners]
        middle = sum(pts, Vector()) / len(pts)
        basis = body.matrix_basis.to_3x3().inverted().transposed()
        normal = (basis @ panel[0].normal).normalized()
        ui = assign(empty(key+' UI',middle+.002*normal,desk,size=.01),root)
        ui.rotation_mode='QUATERNION'
        ui.rotation_quaternion=normal.to_track_quat('-Y','Z')
        return ui

monitor=console_device('computerScreen',(2.296,.205,1.003),(.564,.159,.446))
console_device('computerKeyboard',(2.236,-.142,.793),(.426,.161,.025))
console_device('computerMouse',(2.529,-.155,.799),(.068,.115,.037))
txrot=(math.pi/2,0,0)
assign(text('Inference monitor title','INSPECTION / DEMO',(-.219,-.002,.092),.028,desk,ink,txrot),monitor)
indicators = collection('11_Inspection_Feedback')
for i, (name, xyz) in enumerate(wc.TARGETS.items()):
    signal = mat('Indicator ' + name, '183542', emission=1.35)
    x, y, _ = xyz
    ring(name + ' registration', (x, y, .927), .030, .004, .002, indicators, signal)
    u, v = -.197 + (i % 6)*.079, .021 - (i // 6)*.079
    assign(box(name + ' tile', (u, -.003, v), (.068, .004, .057), indicators, signal, .001),monitor)
    assign(text(name + ' label', name, (u-.024, -.006, v-.009), .024, indicators, lightSteel, txrot),monitor)
lid=console_device('laptop',(2.839,-.168,.903),(.40,.36,.246))
assign(text('Laptop UI title','REVIEW / SIMULATED',(-.154,-.003,.055),.021,desk,ink,txrot),lid)
for k,w in enumerate((.244,.135,.252)):
    assign(box('Laptop note row',(-.15+w/2,-.003,.019-k*.032),(w,.003,.007),desk,ink,.001),lid)
sx,sy,sz=2.970,.245,.810
box('Four-port PoE switch',(sx,sy,sz),(.221,.123,.053),desk,carbon,.007)
port=[]
for i in range(4):
    xx=sx-.079+i*.049
    part('RJ45',f'Port {i+1}',(xx,sy+.050,sz),(.0018,)*3,desk,steel,(0,0,math.pi/2))
    box(f'Link lamp {i+1}',(xx,sy-.062,sz+.010),(.014,.003,.004),desk,switchled,.001)
    port.append((xx,sy+.068,sz))
catalog.place('metal_stool_01',desk,(2.788,-.853,.25),(.363,.365,.50),title='Console stool')
# Four separately editable protected runs; no loop in the clear gap.
for i,(name,path) in enumerate([
 ('Notebook',[port[0],(2.842,.365,.804),(2.843,.306,.801),(2.686,.012,.803),(2.618,-.191,.797)]),
 ('Inference PC',[port[1],(2.911,.370,.797),(3.124,.378,.727),(3.120,.360,.345),(2.873,.357,.308),(2.525,.253,.298)]),
 ('Overhead',[port[2],(3.047,.365,.786),(3.158,.369,.703),(3.159,.37,.094),(3.151,1.22,.051),(1.423,1.268,.047),(1.397,.779,.231),(1.404,.765,2.204),(1.30,.762,2.384),(.192,.757,2.376),(.169,.129,2.360),(.185,.087,2.285)]),
 ('Side',[port[3],(3.097,.371,.790),(3.182,.38,.682),(3.178,.39,.053),(3.185,1.247,.035),(-3.651,1.321,.041),(-3.652,.562,.046),(-3.64,.083,.104),(-3.64,.067,1.775),(-3.588,.070,1.855)]),
]):
    curve('Network '+name,path,.0049,carbon if i%2 else darkSteel,cable)
# Stand-alone tools. Socket origin is the alignment point; body extends toward operator (-Y).
def toolset(label,c,x0,kind):
    root=empty(label+' | socket origin',x0,c,size=.056)
    def at(o):return assign(o,root)
    def b(n,p,d,m,title=.007):return at(box(n,p,d,c,m,title))
    def t(n,p,r,d,m,v=36,w=.002):return at(cyl(n,p,r,d,c,m,v,w))
    def ar(n,a,b,r,m):return at(rod(n,a,b,r,c,m))
    t('Socket base',(0,0,.021),.025,.039,lightSteel)
    at(ring('Socket flange',(0,0,.044),.031,.009,.012,c,darkSteel))
    t('Offset wrench head',(0,0,.076),.035,.045,steel)
    if kind=='vertical':
        b('Yellow torque-cell head',(0,0,.135),(.083,.076,.101),yellow,.017)
        t('Knurled upright grip',(0,0,.263),.039,.182,carbon,48,.008)
        for z in [.191+i*.014 for i in range(11)]:at(ring('Moulded grip groove',(0,0,z),.042,.004,.004,c,graph,36))
        t('Upright butt',(0,0,.359),.044,.029,yellow,40,.004)
        b('LED bezel',(0,-.038,.142),(.034,.010,.044),graph,.006)
        indicator=mat('Vertical tool red signal','DB2020',.04,.32,0,.025)
        b('Operative red status lens',(0,-.044,.142),(.017,.005,.015),indicator,.004)
        b('Thumb membrane',(0,-.044,.172),(.021,.006,.013),orange,.005)
        return root,indicator,None
    ar('Offset shaft',(0,-.010,.083),(0,-.161,.083),.023,lightSteel)
    ar('Interlock collar',(0,-.072,.083),(0,-.124,.083),.029,carbon)
    dur=blue if kind=='blue' else carbon
    ar('Housing can',(0,-.102,.083),(0,-.257,.083),.035,dur)
    ar('Back grip',(0,-.239,.083),(0,-.397,.083),.034,graph)
    for i in range(9):
        ar('Finger indexing grip',(0,-.249-i*.015,.083),(0,-.254-i*.015,.083),.036,carbon)
    ar('End cap',(0,-.396,.083),(0,-.412,.083),.034,dur)
    if kind=='blue':
        ctrl=b('Long trigger paddle',(0,-.244,.121),(.019,.198,.013),lightSteel,.004)
        b('Paddle hinge',(0,-.346,.116),(.025,.034,.023),darkSteel,.005)
    else:
        b('Rubber control pod',(0,-.199,.118),(.048,.103,.012),graph,.005)
        b('Inset LCD',(0,-.174,.124),(.034,.041,.007),pad,.003)
        b('Orange wake key',(0,-.207,.125),(.017,.016,.003),orange,.004)
        ctrl=b('Hold-to-run orange key',(0,-.246,.120),(.021,.025,.013),orange,.005)
    led=mat(label+' signal','49EA9F' if kind=='blue' else 'CBF34A',.10,.22,0,.20)
    ar('Status ring',(0,-.131,.083),(0,-.142,.083),.038,led)
    return root,led,ctrl
yc=collection('07A_Yellow_vertical_red_lamp',tools,'Current vertical inspection tool; red status lens on operator side')
dc=collection('07B_Dark_horizontal_electric',tools,'Editable forward horizontal tool; socket, LCD, switch and control')
bc=collection('07C_Blue_horizontal_lever',tools,'Editable blue cylinder tool with separate hold lever')
ytool,yled,_=toolset('Yellow vertical',yc,(.53,-.795,.905),'vertical')
# Park the upright model flat on the tabletop when not in an inspection shot.
ytool.rotation_euler.y=math.pi/2
dtool,dled,dkey=toolset('Dark horizontal',dc,(0,0,0),'dark')
btool,bled,bkey=toolset('Blue lever',bc,(.59,-.71,.896),'blue')
# Optional scene state: blue variant stored but initially hidden; can activate without rebuilding.
bc.hide_render=True;bc.hide_viewport=True
dtool['socket_axis']='Z';dtool['worker_side']='-Y';dtool['selection']=wc.BASE_POINT
home = target[wc.BASE_POINT].location.copy()
home.z = wc.SOCKET_Z
confirmed_frame = next(f for f, h, _, lamp_value in wc.CYCLE
                       if wc.confirmed(wc.BASE_POINT, (home.x, home.y, home.z+h), lamp_value))
wc.bind_display(bpy.data, wc.BASE_POINT, confirmed_frame)
for f,h,press,light in wc.CYCLE:
    dtool.location=home+Vector((0,0,h));dtool.keyframe_insert(data_path='location',frame=f)
    dkey.location.z=.120-press;dkey.keyframe_insert(data_path='location',frame=f)
    em=dled.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'];em.default_value=.18+light*4;em.keyframe_insert(data_path='default_value',frame=f)
# Modular service wall and recessed luminaires. Leave the evidence sightlines open.
architecture = collection('10_Service_Bay')
enamel = mat('Powder coat / polar grey', '85959F', .23, .39, .035)
trim = mat('Anodized channels', '172531', .56, .34)
diffuser = mat('Opal light cover', 'DFF4FF', emission=3.4)
face = (math.pi/2, 0, 0)
for bay in range(-5, 6):
    x = bay * 1.26
    box('Service panel', (x, 2.86, 1.42), (1.24, .08, 2.50), architecture, enamel, .012)
    box('Service kickplate', (x, 2.805, .22), (1.23, .034, .17), architecture, trim)
    box('Utility rail', (x, 2.80, 1.12), (1.26, .055, .16), architecture, trim)
    box('Rail inlay', (x, 2.767, 1.15), (1.255, .008, .012), architecture, stripe, .001)
    for dx in (-.54, .54):
        for z in (.39, 2.57):
            rod('Panel anchor', (x+dx, 2.809, z), (x+dx, 2.822, z), .014, architecture, darkSteel, 12)
    for i in range(7):
        box('Return grille', (x, 2.81, 2.24+i*.032), (.89, .028, .012), architecture, trim, .003)
for x in (0, 3.78):
    box('Bay header', (x, 2.774, 1.85), (1.11, .06, .38), architecture, trim)
    text('Bay code', 'QC   /   %02d' % (int(x/3.78)+2), (x-.45, 2.739, 1.77), .193, architecture, ink, face)
for y in (.82, 2.45):
    box('Suspended bus', (0, y, 3.12), (12, .13, .11), architecture, trim)
    for x in range(-5, 6, 2):
        catalog.place('mounted_fluorescent_lights', architecture, (x,y,3.03),(1.88,.105,.076))
        box('Lamp emission', (x, y, 2.991), (1.79, .049, .005), architecture, diffuser, .002)
        rod('Suspension', (x, y, 3.16), (x, y, 4), .008, architecture, steel)
# Parts staging beneath the work surface, outside the operator's knee space.
for x in (-.99,.99):
    catalog.place('metal_tool_chest',bench,(x,-.517,.503),(.628,.35,.478))
for x in (-.41,0,.41):
    catalog.place('industrial_pastic_container',bench,(x,-.452,.4),(.318,.438,.272))
# Return wall closes the open side of the set. The glazing sits behind the mullions.
shell = collection('12_Bay_Structure')
glass = mat('North light / frosted glass', '94BBD0', .16, .28, emission=.62)
paint = mat('Blue grey machinery paint', '405A68', .26, .38, .04)
gasket = mat('Graphite rubber', '182329', .02, .73)
box('Return wall', (-5.78, -4.18, 2.65), (.18, 14.28, 5.32), shell, wall, .015)
for i in range(10):
    y = 2.10 - 1.40*i
    box('Insulated spandrel', (-5.65,y,.62), (.12,1.38,1.18), shell, paint)
    box('Service window', (-5.66,y,2.15), (.04,1.32,1.79), shell, glass)
    for z in (1.22, 2.43, 3.06):
        box('Window transom', (-5.57,y,z), (.14,1.40,.056), shell, trim)
    box('Window mullion', (-5.57,y+.69,2.14), (.14,.068,1.91), shell, trim)
    box('Window sill', (-5.53,y,1.19), (.29,1.395,.045), shell, steel)
for x in (-5.46,-2.52,1.26,5.04):
    box('Structural column', (x,2.63,2.38), (.17,.22,4.76), shell, paint)
    box('Column base', (x,2.63,.075), (.34,.39,.15), shell, trim)
    for z in (.27,.43):
        box('Column guard band', (x,2.63,z), (.19,.24,.078), shell, stripe)
    # Keep the roof steel above the camera path.
    box('Roof bearer', (x,-.22,4.86), (.145,6.01,.24), shell, paint)
for y in (.82,2.45):
    box('Hanger support', (0,y,4.0), (11.42,.11,.10), shell, steel)
# Segmented cable covers behind the two stations.
for i in range(10):
    x = -3.28 + .68*i
    box('Cable bridge', (x,1.28,.042), (.673,.228,.09), shell, gasket, .024)
    box('Cable bridge lid', (x,1.28,.089), (.653,.108,.01), shell, stripe, .003)
    for dx in (-.25,.25):
        cyl('Lid fastener', (x+dx,1.28,.095), .009,.004,shell,darkSteel,6,.001)
# Braced, slotted camera portal with separate caps, slide carriage and cable clips.
for sign in (-1,1):
    x = sign*1.40
    rail('Portal diagonal', (x,.72,2.035), (x-sign*.31,.72,2.35), .039, mount, steel)
    box('Corner gusset', (x,.675,2.33), (.109,.016,.128), mount, paint, .005)
    for z in (2.30,2.36):
        rod('Gusset nut', (x,.652,z), (x,.671,z), .012,mount,lightSteel,6)
    box('Extrusion plug', (sign*1.466,.72,2.35), (.014,.076,.076), mount, gasket, .003)
for x in (.12,.95,1.29):
    box('Harness clip', (x,.755,2.37), (.026,.049,.055), mount, gasket, .004)
box('Sliding camera saddle', (.15,.717,2.357), (.21,.114,.094), mount, steel)
for x in (.08,.22):
    rod('Saddle lock', (x,.642,2.356), (x,.67,2.356), .016,mount,graph,6)
for z in (.18,.905,1.71):
    cyl('Mast collar', (-3.61,.03,z), .046,.048,mount,steel,32,.004)
    rod('Mast lock', (-3.61,.03,z), (-3.535,.03,z), .015,mount,graph,16)
for side_x in (-1.40,1.40):
    box('Bench bumper', (side_x,-.85,.82), (.154,.018,.068), bench, gasket, .007)
box('Station ID plate', (-.91,-.852,.825), (.58,.009,.054), bench, trim, .003)
text('Station ID', 'QC  02    /    INSPECTION', (-1.17,-.859,.812), .032, bench, ink, face)

stores = collection('14_Shared_workshop_equipment',d='Poly Haven workshop storage and maintenance equipment')
for x in (-4.54, -3.43):
    catalog.place('steel_frame_shelves_01',stores,(x,2.39,1.071),(1.096,.502,2.142))
    for level, z in enumerate((.135,.640,1.147,1.653)):
        for index in range((3,2,3,1)[level] if x<-4 else (2,3,1,2)[level]):
            catalog.place('industrial_pastic_container',stores,(x-.33+index*.33,2.39,z+.127),(.294,.413,.254))
catalog.place('tool_cart',stores,(-4.88,-1.26,.47),(1.26,.74,.94),angle=math.pi/2)
catalog.place('metal_tool_chest',stores,(-4.93,-.92,1.177),(.52,.33,.47),angle=math.pi/2)
catalog.place('korean_fire_extinguisher_01',stores,(-2.22,2.35,.33),(.28,.367,.66))
catalog.place('power_box_01',stores,(-1.63,2.506,1.535),(.50,.414,.537))
catalog.place('clipboard',stores,(-1.024,.276,.883),(.229,.337,.042),angle=.10)
catalog.place('combination_wrench',stores,(-.72,.283,.872),(.049,.287,.020),angle=-.22)
ratchet=catalog.place('ratchet_wrench',stores,(-.604,.282,.883),(.044,.043,.246))
ratchet.rotation_euler.x=-math.pi/2
for i in range(7):
    catalog.place('modular_airduct_rectangular_01',shell,(-5.4+i*1.8,2.40,3.53),
                  (.56,1.8,.44), piece='tripple', angle=math.pi/2)
for x in (-3.6,0,3.6):
    catalog.place('modular_airduct_rectangular_01',shell,(x,2.11,3.53),(.48,.055,.345),piece='vent_02')
# Registration anchors for the existing editing/compositing workflow.
empty('Operator A · right-hand entry',(-.45,-1.15,.85),rigs,size=.06)
empty('Operator B · right-hand entry',(.56,-1.15,.85),rigs,size=.06)
empty('Console seat eye reference',(2.797,-.861,1.23),rigs,size=.06)
def picture_cam(name,p,t,l=50,ortho=None):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);rigs.objects.link(o);o.location=p
    o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
    d.lens=l;d.sensor_fit='HORIZONTAL';d.sensor_width=36;d.clip_start=.025;d.clip_end=100
    if ortho:d.type='ORTHO';d.ortho_scale=ortho
    return o
hero=picture_cam('CAM_HERO',(6.65,-4.20,4.12),(.76,.12,1.02),54)
over=picture_cam('CAM_OVERHEAD',(.015,-.356,2.124),(.015,-.356,.87),36,2.40)
side=picture_cam('CAM_SIDE',(-3.46,-.036,1.82),(-.24,-.558,1.000),59)
detail=picture_cam('CAM_TOOL_BUTTON',(-.93,-1.42,1.48),(-.22,-.58,1.064),65)
S.camera=hero
def lamp(name,p,t,e,col,ss,sh=None):
    d=bpy.data.lights.new(name,'AREA');d.energy=e;d.color=col
    d.shape='RECTANGLE' if sh else 'DISK';d.size=ss
    if sh:d.size_y=sh
    o=bpy.data.objects.new(name,d);lx.objects.link(o);o.location=p
    o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
lamp('Window wash',(-5.22,.05,2.67),(-1.26,.21,1.06),385,(.71,.86,1),3.6,1.65)
lamp('Long shop key',(-1.8,-2.18,4.60),(0,0,.92),820,(1,.925,.835),3.7,2.0)
lamp('Large cool side fill',(4.9,-2.63,2.95),(0,-.11,.80),395,(.75,.87,1),3.9,2.2)
lamp('Rear metal edge strip',(.8,2.40,3.39),(.1,-.38,.91),655,(.83,.92,1),5.5,.90)
lamp('Soft near side worklight',(-3.55,1.28,2.81),(-.37,-.55,.96),301,(1,.965,.90),2.79,1.36)
for f,name in [(1,'SETUP / SAFE'),(45,'SOCKET SEATED'),(63,'SWITCH PRESSED / SIGNAL'),(95,'RESET'),(112,'TOOL LIFT')]:
    S.timeline_markers.new(name,frame=f)
S['authoring_notes']='Script authored native Blender scene. No workshop image, linked plate or private recording.'
S['ep08_axes']='Blender X = Three X; Blender Y = -Three Z; Blender Z = Three Y. Operator at -Y.'
S['video_aperture']='1080x1440 at 60fps. Evidence windows 1080x460 each. No text embedded except editable unbranded equipment mock UI.'
S['source_ep08']='caa78df824c866a53d1d58a64e74fef19b3fb51f'
S.frame_set(1)
for o in bpy.context.view_layer.objects:o.select_set(False)
bpy.context.view_layer.objects.active=dtool; dtool.select_set(True)
if bpy.context.screen:
    for a in bpy.context.screen.areas:
        if a.type=='VIEW_3D':
            a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.clip_end=100
D={'source':'EP08 fictional native rebuild','fps':S.render.fps,'canvas':[1080,1440],
   'logical_coordinates':'X right, Y rear, Z up; metres, operator -Y',
   'workbench_top_m':.86,'desk_top_m':.78,'bench_width_m':3.0,'gap_m':round(2.552-.67-1.50,3),
   'evidence_aperture':{'overhead':[0,116,1080,460],'side':[0,612,1080,460],'subtitle_baseline_px':1290},
   'camera_profiles':{'CAM_HERO':[1080,1440],'CAM_OVERHEAD':[1080,460],'CAM_SIDE':[1080,460],'CAM_TOOL_BUTTON':[1080,1440]},
   'placements_world':{name:[round(x,5) for x in a.location] for name,a in target.items()},
   'camera_world':{a.name:[round(x,5) for x in a.location] for a in (hero,over,side,detail)},
   'notes':'Bright silver targets are examples only; 11 physical ordered points with independent IDs; dark distractors do not count.'}
# Record raw projection of each target in the true export aspect.
D['confirmed'] = {'point': wc.BASE_POINT, 'frame': confirmed_frame}
bpy.context.view_layer.update()
camera=S.camera
S.render.resolution_y=460
D['overhead_targets_normalized']={}
for n,o in target.items():
    q=world_to_camera_view(S,over,o.location)
    D['overhead_targets_normalized'][n]=[round(float(q.x),7),round(float(1-q.y),7)]
S.render.resolution_y=1440;S.camera=camera
if any(not (0 < u < 1 and 0 < v < 1) for u,v in D['overhead_targets_normalized'].values()):
    raise ValueError('Overhead framing excludes an inspection target')
o=Path(A.output);o.parent.mkdir(parents=True,exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(o.resolve()),compress=True)
Path(A.qc).write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('BLENDER_NATIVE_READY',len(bpy.data.objects),len(bpy.data.materials),str(o.resolve()),flush=True)
