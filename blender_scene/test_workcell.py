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

    def test_clip(self):
        x, y, _ = wc.TARGETS[wc.BASE_POINT]
        frames = [f for f, h, _, light in wc.CYCLE
                  if wc.confirmed(wc.BASE_POINT, (x, y, wc.SOCKET_Z+h), light)]
        self.assertEqual(frames, [63, 78, 85])
        self.assertFalse(wc.confirmed(wc.OPERATOR_POINT, (x, y, wc.SOCKET_Z), 1))


if __name__ == '__main__':
    unittest.main()
