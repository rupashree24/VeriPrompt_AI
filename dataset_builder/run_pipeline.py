"""Collect candidate documents; export only explicitly reviewed evidence."""
import argparse,csv,hashlib,json,re,time
from pathlib import Path
from urllib.parse import urlparse,urljoin
from urllib.robotparser import RobotFileParser
from datetime import datetime,timezone
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'data'/'scheme_collection'
UA='VeriPromptResearch/1.0'

def official(url):
    p=urlparse(url); h=p.hostname or ''
    return p.scheme=='https' and not p.username and not p.password and (h.endswith(('.gov.in','.nic.in')) or h in ('gov.in','nic.in'))

def fetch(url):
    for _ in range(5):
        if not official(url): raise ValueError('Non-government HTTPS URL; manual review required')
        p=urlparse(url); robots=RobotFileParser(); robots.set_url(f'{p.scheme}://{p.netloc}/robots.txt')
        r=requests.get(robots.url,headers={'User-Agent':UA},timeout=20,allow_redirects=False)
        if r.status_code==200: robots.parse(r.text.splitlines())
        elif r.status_code not in (404,410): raise ValueError('Robots policy unavailable')
        if r.status_code==200 and not robots.can_fetch(UA,url): raise ValueError('Robots policy disallows access')
        time.sleep(max(1,robots.crawl_delay(UA) or robots.crawl_delay('*') or 0))
        with requests.get(url,headers={'User-Agent':UA},timeout=(10,40),stream=True,allow_redirects=False) as r:
            if r.is_redirect:
                url=urljoin(url,r.headers['Location']); continue
            r.raise_for_status(); buf=bytearray()
            for chunk in r.iter_content(65536):
                buf.extend(chunk)
                if len(buf)>25*1024*1024: raise ValueError('Document exceeds 25 MB')
            return url,bytes(buf),r.headers.get('Content-Type','')
    raise ValueError('Too many redirects')

def extract(raw,kind):
    if raw.startswith(b'%PDF-'):
        import fitz
        with fitz.open(stream=raw,filetype='pdf') as d: return 'pdf','\n\n'.join(p.get_text() for p in d),[]
    if 'html' not in kind.lower(): raise ValueError('Unsupported content type')
    soup=BeautifulSoup(raw,'html.parser')
    links=[(a.get_text(' ',strip=True),a['href']) for a in soup.select('a[href]')]
    for tag in soup.select('script,style,nav,footer,header,noscript'): tag.decompose()
    main=soup.find('main') or soup.find('article') or soup
    return 'html',main.get_text('\n',strip=True),links

def collect(limit, overrides_only=False):
    OUT.mkdir(parents=True,exist_ok=True); (OUT/'raw').mkdir(exist_ok=True); (OUT/'text').mkdir(exist_ok=True)
    rows=list(csv.DictReader((ROOT/'dataset_builder/scheme_catalog.csv').open(encoding='utf-8-sig')))
    extra=ROOT/'dataset_builder/source_overrides.csv'
    overrides=list(csv.DictReader(extra.open(encoding='utf-8-sig'))) if extra.exists() else []
    cache={}; manifest=[]; discovered=[]
    if overrides_only: rows=[row for row in rows if any(x['scheme_id']==row['scheme_id'] for x in overrides)]
    for row in rows[:limit]:
        sid=row['scheme_id']; urls=[x['url'] for x in overrides if x['scheme_id']==sid] or [row['evidence_url'] or row['source_candidate_url']]
        for url in urls:
            item={'scheme_id':sid,'scheme_name':row['scheme_name'],'requested_url':url,'retrieved_at':datetime.now(timezone.utc).isoformat(),'status':'pending_review'}
            try:
                if url not in cache: cache[url]=fetch(url)
                final,raw,kind=cache[url]; ext,txt,links=extract(raw,kind); digest=hashlib.sha256(raw).hexdigest(); txt=re.sub(r'\n{3,}','\n\n',txt).strip()
                (OUT/'raw'/f'{digest}.{ext}').write_bytes(raw); (OUT/'text'/f'{digest}.txt').write_text(txt,encoding='utf-8')
                item.update(final_url=final,sha256=digest,format=ext,characters=len(txt),status='pending_review' if len(txt)>=200 else 'insufficient_text')
                for title,href in links:
                    link=urljoin(final,href)
                    if official(link) and ('.pdf' in link.lower() or re.search(r'guideline|eligib|faq|scheme|benefit',title,re.I)):
                        discovered.append({'scheme_id':sid,'title':title,'url':link})
            except Exception as e: item.update(status='failed',error=str(e))
            manifest.append(item); print(sid,item['status'],flush=True)
            (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    (OUT/'discovered_links.json').write_text(json.dumps(discovered,indent=2),encoding='utf-8')
    with (OUT/'review_queue.csv').open('w',newline='',encoding='utf-8') as f:
        fields=['scheme_id','sha256','final_url','decision','effective_date','reviewer','notes']; w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for x in manifest:
            if x['status']=='pending_review': w.writerow({k:x.get(k,'') for k in fields})

def export(review):
    manifest=json.loads((OUT/'manifest.json').read_text()); lookup={(x['scheme_id'],x.get('sha256'),x.get('final_url')):x for x in manifest if x['status']=='pending_review'}
    dest=OUT/'approved_documents'; dest.mkdir(exist_ok=True); metadata=[]
    for r in csv.DictReader(Path(review).open(encoding='utf-8-sig')):
        if r['decision'].strip().lower()!='approved': continue
        key=(r['scheme_id'],r['sha256'],r['final_url']); x=lookup.get(key)
        if not x or not r['reviewer'].strip() or not r['notes'].strip(): raise ValueError(f'Invalid approval: {key}')
        name=f"{x['sha256']}.{ 'pdf' if x['format']=='pdf' else 'txt'}"
        source=OUT/('raw' if x['format']=='pdf' else 'text')/name
        (dest/name).write_bytes(source.read_bytes()); metadata.append({**x,**r,'filename':name})
    (OUT/'approved_metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8'); print(f'{len(metadata)} approved associations; {len(set(x["filename"] for x in metadata))} unique documents')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--limit',type=int,default=100); p.add_argument('--export-reviewed'); p.add_argument('--overrides-only',action='store_true'); a=p.parse_args()
    if a.export_reviewed: export(a.export_reviewed)
    else: collect(a.limit,a.overrides_only)
