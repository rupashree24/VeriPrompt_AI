from .common import load,save,OUT

def run(indexed=False):
    pages=load('eligible_pages.json'); facts=load('facts.json'); audit=load('document_audit.json'); lookup={(p['scheme_id'],p['sha256'],p['page'],p['source_url']):p['text'] for p in pages}; invalid=[f for f in facts if f['evidence'] not in lookup.get((f['scheme_id'],f['sha256'],f['page'],f['source_url']),'')]; report={'documents_attempted':len(audit),'integrity_pass':sum(a.get('integrity')=='pass' for a in audit),'eligible_pages':len(pages),'covered_schemes':sorted({p['scheme_id'] for p in pages}),'candidate_facts':len(facts),'invalid_evidence':len(invalid),'index_checked':False,'retrieval_evaluation':'not run; independent labeled queries required'}
    if indexed:
        import faiss
        rows=load('chunks.json'); idx=faiss.read_index(str(OUT/'schemes.faiss')); report['index_checked']=True; report['index_count_matches']=idx.ntotal==len(rows); report['chunk_ids_unique']=len({r['chunk_id'] for r in rows})==len(rows); report['chunks_grounded']=all(r['text'] in lookup.get((r['scheme_id'],r['sha256'],r['page'],r['source_url']),'') for r in rows)
    report['structural_pass']=bool(pages) and not invalid and report['integrity_pass']==len(audit) and (not indexed or all(report[k] for k in ('index_count_matches','chunk_ids_unique','chunks_grounded'))); save('validation_report.json',report); return report

def evaluate_retrieval(queries,k=5):
    from .build_index import search
    hits=[]; recalls=[]
    for q in queries:
        expected={(x['sha256'],x['page']) for x in q['evidence']}
        if not expected: continue
        found={(x['sha256'],x['page']) for x in search(q['question'],k)}; hits.append(bool(expected&found)); recalls.append(len(expected&found)/len(expected))
    return {'k':k,'queries':len(hits),'hit_rate':sum(hits)/len(hits) if hits else None,'recall_at_k':sum(recalls)/len(recalls) if recalls else None}
