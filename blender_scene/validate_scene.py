"""Independent scene-file sanity test: editable parts, no external links and exact socket axes."""
from bpy_extras.object_utils import world_to_camera_view as project
from mathutils import Vector
import bpy,os,json,sys
from pathlib import Path
B=bpy.data;S=bpy.context.scene
D=Path(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else Path('validation.json')
assert S.unit_settings.system=='METRIC'
assert (S.render.resolution_x,S.render.resolution_y,S.render.fps)==(1080,1440,60)
assert not B.libraries and not [a for a in B.images if getattr(a,'filepath','') and a.source not in ('GENERATED','VIEWER') and not a.packed_file]
assert len(B.objects)>=460
assert 'CREDITS.md' in B.texts
assert sum(o.name.startswith('Port ') and o.get('author')=='MrFreez' for o in S.objects)==4
assert sum('V_slot_profile' in o.get('source','') for o in S.objects)>=17
panel=B.objects['Workcell tabletop'];control=B.objects['Independent console']
edge=panel.location.x+panel.dimensions.x/2
desk_points=[part.matrix_world@Vector(v) for part in control.children for v in part.bound_box]
gap=min(pt.x for pt in desk_points)-edge
assert len({o.get('asset') for o in S.objects if o.get('asset')}) >= 18
assert all(len(B.objects[f'P{j:02} silver hex cap'].data.vertices)>1000 for j in range(1,12))
assert abs(gap-.382)<1e-5
assert abs(panel.location.z+panel.dimensions.z/2-.86)<1e-5
assert abs(max(pt.z for pt in desk_points)-.78)<1e-5
assert len([a for a in B.objects if a.name.startswith('Network ')])==4
asset_names=[a.name for a in B.collections if a.asset_data]
assert len(asset_names)>=8
C=B.objects['CAM_OVERHEAD']; S.render.resolution_y=460
ordered=[]
for j in range(1,12):
 o=B.objects[f'P{j:02}'];u=project(S,C,o.location)
 assert o['order']==j and .03<u.x<.97 and .025<u.y<.975 and u.z>0
 ordered.append([o.name,round(float(u.x),5),round(float(1-u.y),5)])
assert len([a for a in B.objects if a.name.startswith('D') and len(a.name)>7 and a.name[1:3].isdigit() and 'dark base' in a.name])==9
S.render.resolution_y=1440
H=B.objects['CAM_HERO']; coverage={}
for n in ('Workcell tabletop','Independent console','CAM 01 · overhead · body rig','CAM 02 · side · body rig','Console stool'):
    p=project(S,H,B.objects[n].location)
    assert .01<p.x<.99 and .015<p.y<.985 and p.z>0,(n,list(p))
    coverage[n]=[float(p.x),float(1-p.y)]
root=B.objects['Dark horizontal | socket origin']
key=B.objects['Hold-to-run orange key']
led=B.materials['Dark horizontal signal'].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength']
assert root['socket_axis']=='Z' and root['worker_side']=='-Y' and key.parent==root
assert all(abs(x)<1e-6 for x in root.rotation_euler)
results={}
for f in (1,45,63,85,95,112):
    S.frame_set(f)
    results[str(f)]=[round(float(root.location.z),5),round(float(key.location.z),5),round(float(led.default_value),5)]
t=B.objects['P05'].location
S.frame_set(63)
err=(root.location.xy-t.xy).length
assert err<.00001 and abs(root.location.z-.972)<.00001
assert results['1'][0]>results['45'][0] and results['63'][1]<results['45'][1]-.005
assert results['63'][2]>4 and results['95'][2]<.5
r={'blender':bpy.app.version_string,'objects':len(B.objects),'mesh_objects':len([o for o in B.objects if o.type=='MESH']),'materials':len(B.materials),
   'public_external_links':0,'table_gap_m':round(gap,5),'fps':S.render.fps,'network_curves':4,
   'asset_collections':asset_names,'visible_hero_centres':coverage,'framed_overhead_points':ordered,'socket_xy_error_m':err,
   'tool_keyframe_measurements':results}
D.parent.mkdir(parents=True,exist_ok=True)
D.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
print('SCENE_QC_PASS',json.dumps(r,ensure_ascii=False),flush=True)
