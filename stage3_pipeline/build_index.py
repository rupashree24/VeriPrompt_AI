from .common import load,save,OUT
MODEL='sentence-transformers/all-MiniLM-L6-v2'
def chunks():
    result=[]; seen=set()
    for p in load('eligible_pages.json'):
        words=p['text'].split()
        for start in range(0,len(words),95):
            t=' '.join(words[start:start+120]); key=(p['scheme_id'],p['sha256'],p['page'],t)
            if key in seen: continue
            seen.add(key); result.append({**p,'text':t,'chunk_id':f'{p["source"]}:{p["page"]}:{start}'})
            if start+120>=len(words): break
    return result
def run():
    import faiss,numpy as np
    from sentence_transformers import SentenceTransformer
    rows=chunks()
    if not rows: raise ValueError('No eligible pages; review documents or use --demo')
    model=SentenceTransformer(MODEL); x=np.ascontiguousarray(model.encode([r['scheme_name']+' '+r['text'] for r in rows],normalize_embeddings=True),dtype='float32')
    index=faiss.IndexFlatIP(x.shape[1]); index.add(x); faiss.write_index(index,str(OUT/'schemes.faiss')); save('chunks.json',rows); save('index_config.json',{'model':MODEL,'dimension':x.shape[1],'count':len(rows)}); return len(rows)
def search(query,k=5):
    import faiss,numpy as np
    from sentence_transformers import SentenceTransformer
    config=load('index_config.json'); rows=load('chunks.json'); idx=faiss.read_index(str(OUT/'schemes.faiss')); model=SentenceTransformer(config['model']); q=np.ascontiguousarray(model.encode([query],normalize_embeddings=True),dtype='float32'); scores,ids=idx.search(q,min(k,len(rows))); return [{**rows[i],'score':float(s)} for s,i in zip(scores[0],ids[0]) if i>=0]
