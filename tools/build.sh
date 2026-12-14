#!/bin/bash
# Usage: HUB_PASS=... bash tools/build.sh
# Encrypts src/lists.json (made by tools/xlsx2lists.py) into public/lists.enc.json and writes public/meta.json.
set -e
cd "$(dirname "$0")/.."
mkdir -p build src
python3 - <<'PY'
import json,datetime
l=json.load(open('src/lists.json'))
today=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).strftime('%Y-%m-%d')
l['updated']=today
json.dump(l,open('build/lists.json','w'),ensure_ascii=False)
json.dump({'updated':today,'sheetRevision':l['sheetRevision']},open('public/meta.json','w'))
print(open('public/meta.json').read())
PY
node tools/encrypt.mjs build/lists.json public/lists.enc.json
