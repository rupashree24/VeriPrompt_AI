import json
from pathlib import Path

def build_index(chunks,folder='vector_store',model_name='sentence-transformers/all-MiniLM-L6-v2'):
    import faiss
    from sentence_transformers import SentenceTransformer
    if not chunks: raise ValueError('No document chunks')
    model=SentenceTransformer(model_name)
    vectors=model.encode([c['text'] for c in chunks],normalize_embeddings=True).astype('float32')
    index=faiss.IndexFlatIP(vectors.shape[1]); index.add(vectors)
    p=Path(folder); p.mkdir(exist_ok=True,parents=True)
    faiss.write_index(index,str(p/'index.faiss'))
    (p/'metadata.json').write_text(json.dumps(chunks,indent=2),encoding='utf-8')
    (p/'index_config.json').write_text(json.dumps({'model':model_name,'dimension':vectors.shape[1],'count':len(chunks)},indent=2),encoding='utf-8')
    return model,index,chunks

def load_index(folder='vector_store'):
    import faiss
    from sentence_transformers import SentenceTransformer
    p=Path(folder)
    config=json.loads((p/'index_config.json').read_text(encoding='utf-8')) if (p/'index_config.json').is_file() else {'model':'sentence-transformers/all-MiniLM-L6-v2'}
    return SentenceTransformer(config['model']),faiss.read_index(str(p/'index.faiss')),json.loads((p/'metadata.json').read_text(encoding='utf-8'))
