#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
python viewer/web.py
cf deploy dist --dry-run
python - <<'PY'
import json
from pathlib import Path
p=Path('.cloudflare/output/v1/workers/default/worker.config.json')
cfg=json.loads(p.read_text())
assert cfg['name']=='ciutat'
cfg.update(domains=['ciutat.arivibes.com'],workersDev=False,previewUrls=False)
p.write_text(json.dumps(cfg))
PY
cf deploy --prebuilt "$@"
