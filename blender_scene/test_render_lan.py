import base64
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import render_lan as client


class TestClient(unittest.TestCase):
    def test_all_shots(self):
        for shot in client.SHOTS:
            spec = client.payload(shot)
            code = base64.b64decode(spec['source']['b64'], validate=True)
            compile(code, shot, 'exec')
            for unwanted in (b'read_factory_settings', b'save_as_mainfile', b'bpy.ops.render', b'Path(A.', b'__file__'):
                self.assertNotIn(unwanted, code, shot)
            self.assertEqual(spec['frames'][0] == 1, shot == 'motion')

    def exercise(self, shot, responses, result):
        with tempfile.TemporaryDirectory() as tmp, patch('sys.argv', [
            'render_lan.py', '--server', 'http://mock', '--shot', shot, '--out', tmp
        ]), patch('urllib.request.build_opener') as opener, patch('time.sleep'):
            call = opener.return_value.open
            call.side_effect = [io.BytesIO(x) for x in [b'{}', b'{"id":9}', *responses]]
            client.main()
            self.assertEqual(json.loads(call.call_args_list[1].args[0].data), client.payload(shot))
            self.assertEqual(call.call_args.args[0].full_url, 'http://mock/api/jobs/9/' + result)
            self.assertEqual(next(Path(tmp).iterdir()).read_bytes(), responses[-1])

    def test_still(self):
        self.exercise('hero', [b'{"status":"queued"}', b'{"status":"running"}',
                      b'{"status":"done"}', b'\x89PNG\r\n\x1a\n'], 'frames/69')

    def test_video(self):
        self.exercise('motion', [b'{"status":"done"}', b'0000ftyp'], 'result')

    def test_failure(self):
        with self.assertRaisesRegex(RuntimeError, 'failed: missing scene'):
            self.exercise('hero', [b'{"status":"failed"}', b'missing scene'], 'log')


if __name__ == '__main__':
    unittest.main()
