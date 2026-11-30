from .common import load,save
from .extract_schemes import FIELDS
def run():
    schemes={}
    for p in load('document_audit.json'):
        schemes.setdefault(p['scheme_id'],{'scheme_id':p['scheme_id'],'scheme_name':p['scheme_name'],'fields':{f:[] for f in sorted(FIELDS)}})
    for f in load('facts.json'): schemes[f['scheme_id']]['fields'][f['field']].append(f)
    result=list(schemes.values()); save('schemes.json',result); return result
