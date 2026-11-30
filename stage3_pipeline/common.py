from pathlib import Path
import json, re, unicodedata
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'data/scheme_collection'
OUT=ROOT/'data/stage3_generated'
def save(name,obj):
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def load(name): return json.loads((OUT/name).read_text(encoding='utf-8'))
def normalize(s):
    return re.sub(r'\s+',' ',unicodedata.normalize('NFC',s)).strip()
