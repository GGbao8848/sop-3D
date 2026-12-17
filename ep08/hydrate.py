"""Verify and unpack synthetic assets in a fresh clone, without external network."""
from pathlib import Path,PurePosixPath
from hashlib import sha256
from tempfile import NamedTemporaryFile
import argparse,json,os,zipfile
P=Path(__file__).resolve().parent
I=json.loads((P/'asset-packs/index.json').read_text(encoding='utf-8'))
s=argparse.ArgumentParser()
s.add_argument('--pack',choices=[a['name'] for a in I],action='append',help='Omit to expand all three packs.')
q=s.parse_args()
def good(a,b):
    return len(a)==b['size'] and sha256(a).hexdigest()==b['sha256']
for pack in I:
    if q.pack and pack['name'] not in q.pack:continue
    with NamedTemporaryFile(delete=False,suffix='.zip') as tmp:
        path=Path(tmp.name); sh=sha256();size=0
        for part in pack['chunks']:
            b=(P/part['path']).read_bytes()
            assert good(b,part),'damaged chunk: '+part['path']
            tmp.write(b);sh.update(b);size+=len(b)
        assert sh.hexdigest()==pack['sha256'] and size==pack['size'],pack['name']
    try:
        by={f['path']:f for f in pack['entries']}
        with zipfile.ZipFile(path) as z:
            assert set(z.namelist())==set(by),pack['name']
            for k in z.namelist():
                j=PurePosixPath(k); f=P/k
                assert not j.is_absolute() and '..' not in j.parts and f.resolve().is_relative_to(P),k
                b=z.read(k);assert good(b,by[k]),k
                f.parent.mkdir(parents=True,exist_ok=True)
                if f.exists():
                    if good(f.read_bytes(),by[k]):continue
                    raise ValueError('Refusing to overwrite edited media '+k)
                f.write_bytes(b)
        print(pack['name'],len(by),'verified assets')
    finally:path.unlink()
