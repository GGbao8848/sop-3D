"""Check the evaluated, reopened Blender scene, including stale signals."""
import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import workcell as wc

scene = bpy.context.scene
shot = sys.argv[sys.argv.index('--') + 1]
point, before, after = {
    'base': (wc.BASE_POINT, 62, 63),
    'operator': (wc.OPERATOR_POINT, 300, 325),
}[shot]

for frame, expected in [(1, []), (before, []), (after, [point]), (scene.frame_end, [point])]:
    scene.frame_set(frame)
    lit = []
    for name in wc.TARGETS:
        mat = bpy.data.materials['Indicator ' + name]
        for suffix in (' tile', ' registration'):
            assert bpy.data.objects[name + suffix].active_material == mat
        shader = mat.node_tree.nodes.get('Principled BSDF')
        if shader.inputs['Emission Color'].default_value[1] > .5:
            lit.append(name)
    if lit != expected:
        raise ValueError((shot, frame, lit, expected))
print('DISPLAY_PASS', shot, point)
