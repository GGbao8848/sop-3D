"""Native-time PBR render of the two-shot workcell animation, no interpolation."""
from pathlib import Path
import argparse,math,sys,time
import bpy
p=argparse.ArgumentParser()
p.add_argument('--frames',nargs='+',type=float)
p.add_argument('--start',type=int,default=0);p.add_argument('--end',type=int)
p.add_argument('--fps',type=int,choices=(24,30,60),default=24)
p.add_argument('--worker-count',type=int,default=1);p.add_argument('--worker-index',type=int,default=0)
p.add_argument('--scale',type=int,default=100);p.add_argument('--samples',type=int,default=4)
p.add_argument('--output-dir',required=True);p.add_argument('--refined',action='store_true')
q=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT'
s.render.resolution_x=1080;s.render.resolution_y=1440;s.render.resolution_percentage=q.scale
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
s.eevee.taa_render_samples=q.samples
def opt(o,k,v):
 if hasattr(o,k):
  try:setattr(o,k,v)
  except (AttributeError,ValueError,TypeError):pass
if not q.refined:
 opt(s.eevee,'shadow_ray_count',1);opt(s.eevee,'shadow_step_count',4);opt(s.eevee,'use_raytracing',False)
 opt(s.eevee,'use_volume_shadows',False)
 for light in bpy.data.lights:opt(light,'use_shadow_jitter',False)
d=Path(q.output_dir).resolve();d.mkdir(exist_ok=True,parents=True)
cnt=round(s.frame_end/s.render.fps*q.fps)
f=q.frames
inputs=[(round(v),v) for v in f] if f else [(i+1,1+i*s.render.fps/q.fps) for i in range(q.start,min(q.end if q.end is not None else cnt,cnt)) if i%q.worker_count==q.worker_index]
for index,v in inputs:
 dest=d/f'c{index:04d}.jpg'
 if dest.exists() and dest.stat().st_size>2048: continue
 # request the exact Blender sample at real output time; half-frames are re-rendered, not blended.
 a=math.floor(v);s.frame_set(a,subframe=v-a)
 s.camera=bpy.data.objects['Cinema A / low walking and grasp' if v<191 else 'Cinema B / settle and operate']
 s.render.filepath=str(dest);t=time.perf_counter()
 bpy.ops.render.render(write_still=True)
 print('CINEMA_RENDER',index,v,s.camera.name,f'{time.perf_counter()-t:.3f}',flush=True)
