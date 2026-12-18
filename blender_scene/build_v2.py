"""Run with Python from any directory. Requires Blender 4.3 and a full checkout."""
import argparse
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--blender', default='blender')
    parser.add_argument('--out', type=Path, default=ROOT / 'output_v7')
    args = parser.parse_args()
    out = args.out.resolve()
    for name in ('equipment.blend', 'operator.blend', 'hardware.blend', 'approach.json', 'operation.json', 'CREDITS.md'):
        if not (ASSETS / name).is_file():
            raise FileNotFoundError(ASSETS / name)
    out.mkdir(parents=True, exist_ok=False)
    base = out / 'station.blend'
    operator = out / 'operator.blend'

    def run(scene, script, *params):
        cmd = [args.blender, '-b']
        if scene:
            cmd.append(str(scene))
        cmd.extend(['--python-exit-code', '5', '--python', str(ROOT / script), '--'])
        subprocess.run(cmd + list(map(str, params)), cwd=out, check=True)

    run(None, 'build_scene.py', '--output', base, '--qc', out / 'layout.json')
    run(base, 'validate_scene.py', out / 'geometry.json')
    run(base, 'check_display.py', 'base')
    run(base, 'operator_cinematic/add_cinematic_operator.py',
        '--output', operator, '--report', out / 'motion.json')
    run(operator, 'check_display.py', 'operator')
    run(operator, 'operator_cinematic/validate_cinema.py', out / 'motion.json', out / 'cinema.json')
    run(base, 'render_views.py', '--output-dir', out / 'views',
        '--frame', 69, '--scale', 50, '--samples', 18)
    subprocess.run([args.blender, '-b', str(operator), '-o', str(out / 'operator_####'),
                    '-F', 'PNG', '-f', '325'], check=True, cwd=out)


if __name__ == '__main__':
    main()
