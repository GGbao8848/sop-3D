"""Submit a self-contained V2 preview to Blender Render Server. Python 3.9+."""
import argparse
import base64
import json
import os
from pathlib import Path
import time
import urllib.request

ROOT = Path(__file__).resolve().parent
HEAD = ROOT.parent / 'ep08/stable/assets/ep07/scene/head-data.js'
SHOTS = {
    'hero': ('CAM_HERO', 69, 1440),
    'top': ('CAM_OVERHEAD', 69, 460),
    'side': ('CAM_SIDE', 69, 460),
    'button': ('CAM_TOOL_BUTTON', 69, 1440),
    'approach': (None, 125, 1440),
    'grip': (None, 190, 1440),
    'operator': (None, 325, 1440),
    'motion': (None, 408, 1440),
}


def section(path, start, stop):
    source = path.read_text(encoding='utf8')
    # Fail closed if local CLI or file-writing boundaries have changed.
    if source.count(start) != 1 or source.count(stop) != 1:
        raise ValueError(f'Check server build boundaries in {path}')
    body = source[source.index(start):source.index(stop)]
    if not body or 'save_as_mainfile' in body or 'bpy.ops.render' in body:
        raise ValueError('Expected a scene-only script')
    return body


def bundle(shot):
    camera, frame, _ = SHOTS[shot]
    model = (ROOT / 'workcell.py').read_text(encoding='utf8')
    build = section(ROOT / 'build_scene.py', 'bpy.ops.wm.read_factory_settings', 'o=Path(A.output)')
    # runner.py keeps its Scene reference across exec. Only remove startup objects.
    reset = 'bpy.ops.wm.read_factory_settings(use_empty=True)'
    if not build.startswith(reset):
        raise ValueError('Check Blender startup handling before uploading')
    build = """for obj in list(bpy.context.scene.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
""" + build[len(reset):].replace('A.samples', '18')
    imports = """import bpy, math, json, sys, types, struct, base64, hashlib, re
from mathutils import Vector, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view
"""
    source = imports + "wc = types.ModuleType('workcell')\n"
    source += f"exec({model!r}, wc.__dict__)\n"
    # Use separate globals so Blender's worker and the two scripts cannot shadow one another.
    source += f"exec({build!r}, dict(globals()))\n"
    if camera:
        source += f"bpy.context.scene.camera = bpy.data.objects[{camera!r}]\n"
    else:
        op = section(ROOT / 'operator_cinematic/add_cinematic_operator.py',
                     'S=bpy.context.scene; B=bpy.data', 'p=Path(A.output)')
        op = op.replace("HD=Path(A.head_data).read_text(encoding='utf8')",
                        'HD=' + repr(HEAD.read_text(encoding='utf8')))
        op = op.replace("S.render.engine='BLENDER_EEVEE_NEXT'", "S.render.engine='CYCLES'")
        op = op.replace('S.eevee.taa_render_samples=8', '')
        op = op.replace('for fc in tool.animation_data.action.fcurves:', """
anim = tool.animation_data
if hasattr(anim.action, 'fcurves'):
 curves = anim.action.fcurves
else:
 from bpy_extras.anim_utils import action_get_channelbag_for_slot
 curves = action_get_channelbag_for_slot(anim.action, anim.action_slot).fcurves
for fc in curves:""")
        source += f"exec({op!r}, dict(globals()))\n"
    source += f"bpy.context.scene.frame_set({1 if shot == 'motion' else frame})\n"
    for block in (source, model, build, op if not camera else ''):
        compile(block, '<workcell>', 'exec')
    return 'exec(' + repr(source) + ', {})\n'


def payload(shot):
    _, end, height = SHOTS[shot]
    motion = shot == 'motion'
    code = bundle(shot).encode()
    return dict(name='workcell_v4_' + shot, frames=[1 if motion else end, end],
                resolution=[540, height // 2], samples=18, fps=60,
                output='mp4' if motion else 'png',
                source=dict(type='script', b64=base64.b64encode(code).decode()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--server', default=os.getenv('RENDER_SERVER'))
    parser.add_argument('--shot', choices=SHOTS, default='hero')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--out', type=Path, default=Path('build/lan'))
    args = parser.parse_args()
    spec = payload(args.shot)
    body = json.dumps(spec).encode()
    if len(body) > 200_000_000:
        raise ValueError('Upload exceeds server limit')
    print(args.shot, spec['frames'], spec['resolution'], len(body), 'bytes')
    if args.dry_run:
        return
    if not args.server:
        parser.error('Set RENDER_SERVER or pass --server')
    base = args.server.rstrip('/') + '/api'
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def get(path, data=None):
        req = urllib.request.Request(base + path, data=data,
                                     headers={'Content-Type': 'application/json'})
        with opener.open(req, timeout=90) as response:
            return response.read()

    print(json.loads(get('/health')))
    job = int(json.loads(get('/jobs', body))['id'])
    route = '/jobs/' + str(job)
    print('Submitted', base + route, flush=True)
    while True:
        status = json.loads(get(route + '/progress'))['status']
        if status == 'done':
            break
        if status not in ('queued', 'running'):
            raise RuntimeError(status + ': ' + get(route + '/log').decode(errors='replace')[-2000:])
        time.sleep(3)
    motion = args.shot == 'motion'
    data = get(route + ('/result' if motion else '/frames/' + str(spec['frames'][1])))
    if not (data[4:8] == b'ftyp' if motion else data.startswith(b'\x89PNG\r\n\x1a\n')):
        raise ValueError('Unexpected result format for ' + route)
    args.out.mkdir(parents=True, exist_ok=True)
    output = args.out / (f'{args.shot}_{job}' + ('.mp4' if motion else '.png'))
    output.write_bytes(data)
    print(output.resolve())


if __name__ == '__main__':
    main()
