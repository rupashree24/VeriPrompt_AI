import csv
from pathlib import Path
from .common import load,save
REVIEW=Path(__file__).with_name('review.csv')
def run(include_historical=False,allow_candidates=False):
    rows=list(csv.DictReader(REVIEW.open(encoding='utf-8-sig',newline='')))
    decisions={(r['scheme_id'],r['sha256'],r['final_url']):r for r in rows}
    eligible=[]; held=[]
    for p in load('clean_pages.json'):
        r=decisions.get((p['scheme_id'],p['sha256'],p['source_url']),{}); d=r.get('decision'); version=r.get('effective_date','')
        # Historical approval requires explicit date and reviewer; candidates are demo-only.
        approved=d in ('approved','historical_approved') and bool(version and r.get('reviewer') and r.get('notes')) and not r['reviewer'].lower().startswith('ai ')
        ok=(approved and (d=='approved' or include_historical)) or (allow_candidates and d=='candidate_accept')
        p={**p,'policy_status':d or 'unreviewed','effective_date':version,'reviewer':r.get('reviewer','')}
        if ok and not p['flags']: eligible.append(p)
        else: held.append({**p,'reason':'page quality or policy approval gate'})
    save('eligible_pages.json',eligible); save('held_pages.json',held); return eligible
