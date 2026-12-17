"""Render matched workcell plates from the editable file; no overlay or compositing baked in."""
import argparse,json,sys
from pathlib import Path
import bpy
P=argparse.ArgumentParser()
P.add_argument('--output-dir',default='renders')
P.add_argument('--camera',action='append',choices=['hero','overhead','side','button'])
P.add_argument('--scale',type=int,default=100)
P.add_argument('--samples',type=int,default=24)
P.add_argument('--denoise',action='store_true',help='Requires Blender build with a denoiser (official builds).')
P.add_argument('--frame',type=int,default=69)
Q=P.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
S=bpy.context.scene;D=Path(Q.output_dir).resolve();D.mkdir(exist_ok=True,parents=True)
sizes={'hero':('CAM_HERO',1080,1440),'overhead':('CAM_OVERHEAD',1080,460),'side':('CAM_SIDE',1080,460),'button':('CAM_TOOL_BUTTON',1080,1440)}
for key in Q.camera or list(sizes):
    name,w,h=sizes[key]; S.camera=bpy.data.objects[name]
    S.frame_set(Q.frame);S.cycles.samples=Q.samples; S.cycles.use_denoising=Q.denoise; S.cycles.adaptive_threshold=.022
    S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=Q.scale
    S.render.filepath=str(D/(key+'.png'))
    bpy.ops.render.render(write_still=True)
    print('VIEW_RENDERED',key,w,h,Q.scale,Q.frame,S.render.filepath,flush=True)
