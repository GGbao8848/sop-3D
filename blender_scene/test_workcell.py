import json
import math
from pathlib import Path
import unittest
import workcell as wc


class TestCycle(unittest.TestCase):
    def test_layout(self):
        self.assertEqual(list(wc.TARGETS), [f'P{i:02}' for i in range(1, 12)])
        self.assertEqual(len(set(wc.TARGETS.values())), 11)
        for x, y, _ in wc.TARGETS.values():
            self.assertLess(abs(x-.015), 1.2)
            self.assertLess(abs(y+.356), 1.2*460/1080)

    def test_gate(self):
        for name, (x, y, _) in wc.TARGETS.items():
            self.assertFalse(wc.confirmed(name, (x, y, wc.SOCKET_Z), 0))
            self.assertFalse(wc.confirmed(name, (x+.01, y, wc.SOCKET_Z), 1))
            self.assertFalse(wc.confirmed(name, (x, y, wc.SOCKET_Z+.01), 1))
            self.assertTrue(wc.confirmed(name, (x, y, wc.SOCKET_Z), 1))

    def test_approach(self):
        path = Path(__file__).resolve().parent / 'assets' / 'approach.json'
        motion = json.loads(path.read_text(encoding='utf8'))
        self.assertEqual(motion['fps'], wc.FPS)
        for name in ('hip', 'pelvis', 'head', 'chest', 'arm.R', 'arm.L', 'boot.R', 'boot.L'):
            track = motion[name]
            self.assertEqual(len(track), 145)
            for sample in track:
                self.assertEqual(len(sample), 5 if name.startswith('boot.') else 3)
                self.assertTrue(all(math.isfinite(v) for v in sample))
        for name in ('boot.R', 'boot.L'):
            stance = motion[name][125:]
            self.assertLess(max(math.dist(a[:3], stance[-1][:3]) for a in stance), .001)
        self.assertGreater(motion['hip'][-1][1] - motion['hip'][0][1], 1.3)

    def test_clip(self):
        x, y, _ = wc.TARGETS[wc.BASE_POINT]
        frames = [f for f, h, _, light in wc.CYCLE
                  if wc.confirmed(wc.BASE_POINT, (x, y, wc.SOCKET_Z+h), light)]
        self.assertEqual(frames, [63, 78, 85])
        self.assertFalse(wc.confirmed(wc.OPERATOR_POINT, (x, y, wc.SOCKET_Z), 1))


if __name__ == '__main__':
    unittest.main()
