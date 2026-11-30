import hashlib, json, unicodedata
import pymupdf
from bs4 import BeautifulSoup
from .common import SRC,save,normalize

def clean(s):
    bad=sum(unicodedata.category(c) in ('Cc','Co','Cs') and c not in '\n\r\t' or c=='\ufffd' for c in s)
    return normalize(''.join(' ' if unicodedata.category(c) in ('Cc','Co','Cs') or c=='\ufffd' else c for c in s)),bad/max(len(s),1)

def run():
    manifest=json.loads((SRC/'manifest.json').read_text(encoding='utf-8-sig')); pages=[]; audit=[]; seen=set()
    for m in manifest:
        if m.get('status')!='pending_review': continue
        h=m['sha256']; key=(m['scheme_id'],h); a={**m,'issues':[]}; audit.append(a)
        if key in seen: a['issues'].append('duplicate mapping'); continue
        seen.add(key)
        try:
            raw=(SRC/'raw'/f"{h}.{m['format']}").read_bytes()
            if hashlib.sha256(raw).hexdigest()!=h: raise ValueError('hash mismatch')
            if m['format']=='pdf':
                with pymupdf.open(stream=raw,filetype='pdf') as doc: texts=[p.get_text(sort=True) for p in doc]
            else:
                soup=BeautifulSoup(raw,'html.parser')
                for tag in soup.select('script,style,nav,header,footer,noscript'): tag.decompose()
                texts=[(soup.find('main') or soup.find('article') or soup.body or soup).get_text(' ',strip=True)]
            for i,t in enumerate(texts,1):
                text,ratio=clean(t); flags=[]
                if ratio>.005: flags.append('corrupt glyphs')
                if len(text)<100: flags.append('short or scanned page')
                pages.append({'scheme_id':m['scheme_id'],'scheme_name':m['scheme_name'],'sha256':h,'source':f'{m["scheme_id"]}_{h[:12]}','source_url':m['final_url'],'page':i,'text':text,'flags':flags})
            a['integrity']='pass'; a['pages']=len(texts)
        except Exception as e: a['integrity']='fail'; a['issues'].append(str(e))
    save('clean_pages.json',pages); save('document_audit.json',audit)
    return pages,audit
