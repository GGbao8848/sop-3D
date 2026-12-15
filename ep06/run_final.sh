#!/usr/bin/env bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
while ! python - <<'PY'
from pathlib import Path
import json
a=json.load(open('capture-plan.json'))
raise SystemExit(0 if all(Path(f"rush/{d['id']}-{d['n']-1:04}.json").is_file() for d in a if d['id']!='four-confirm') else 1)
PY
do sleep 12
done
if [[ ! -e rush/four-confirm-0000.json ]]; then python capture60.py 0 four-confirm;fi
if [[ ! -f score.wav ]]; then python music.py;fi
JOBS=${JOBS:-4} python -u compose60.py
file='export/EP06_螺柱竖直修正版_1080p60.mp4'
python qa60.py "$file"
