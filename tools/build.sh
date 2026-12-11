#!/bin/bash
# Usage: HUB_PASS=... tools/build.sh <schedule-read.json> <benchmark-read.json>
set -e
cd "$(dirname "$0")/.."
mkdir -p build src
python3 tools/convert.py "$1" > build/schedule.json
python3 tools/convert.py "$2" > build/benchmark.json
python3 - <<'PY'
import json,datetime
s=json.load(open('build/schedule.json')); b=json.load(open('build/benchmark.json'))
s['url']='https://claude.ai/artifact/PZ9wFci2fdwMA7HBpW5tWX'; b['url']='https://claude.ai/artifact/W3KwhSA7R2mTkvriAqf3YB'
json.dump({'schedule':s,'benchmark':b},open('build/docs.json','w'),ensure_ascii=False)
l=json.load(open('src/lists.json'))
today=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).strftime('%Y-%m-%d')
l['updated']=today
json.dump(l,open('build/lists.json','w'),ensure_ascii=False)
json.dump({'updated':today,'sheetRevision':l['sheetRevision'],'scheduleRev':s['rev'],'benchmarkRev':b['rev']},open('public/meta.json','w'))
print(open('public/meta.json').read())
PY
node tools/encrypt.mjs build/lists.json public/lists.enc.json
node tools/encrypt.mjs build/docs.json public/docs.enc.json
ls -la public
