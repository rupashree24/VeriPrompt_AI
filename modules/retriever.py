class Retriever:
    def __init__(self,model,index,chunks): self.model,self.index,self.chunks=model,index,chunks
    def search(self,query,k=5):
        v=self.model.encode([query],normalize_embeddings=True).astype('float32')
        scores,ids=self.index.search(v,min(k,len(self.chunks)))
        return [{**self.chunks[i],'similarity':float(s)} for s,i in zip(scores[0],ids[0]) if i>=0]
    def similarity(self,a,b):
        v=self.model.encode([a,b],normalize_embeddings=True)
        return float(v[0]@v[1])

class LocalRetriever:
    """Offline lexical baseline, not a semantic embedding model."""
    def __init__(self,chunks):
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.chunks=chunks; self.model=TfidfVectorizer(); self.matrix=self.model.fit_transform([c['text'] for c in chunks])
    def search(self,query,k=5,scheme_id=None):
        scores=(self.matrix@self.model.transform([query]).T).toarray().ravel()
        ranked=scores.argsort()[::-1]
        if scheme_id:
            ranked=[i for i in ranked if self.chunks[i].get('scheme_id')==scheme_id]
        return [{**self.chunks[i],'similarity':float(scores[i])} for i in ranked[:k]]
    def similarity(self,a,b):
        v=self.model.transform([a,b]); return float((v[0]@v[1].T).toarray()[0,0])


class Stage3Retriever:
    """Load and query the repository's Stage 3 government-scheme FAISS index."""
    def __init__(self, folder='data/stage3_generated', model_name=None):
        import json
        from pathlib import Path
        import faiss
        from sentence_transformers import SentenceTransformer

        folder = Path(folder)
        config = json.loads((folder / 'index_config.json').read_text(encoding='utf-8'))
        indexed_model = config.get('model','sentence-transformers/all-MiniLM-L6-v2')
        if model_name and model_name != indexed_model:
            raise ValueError(f'Embedding model {model_name} does not match the saved FAISS index model {indexed_model}; rebuild the index in Knowledge Base Manager.')
        self.model = SentenceTransformer(indexed_model)
        self.index = faiss.read_index(str(folder / 'schemes.faiss'))
        self.chunks = json.loads((folder / 'chunks.json').read_text(encoding='utf-8'))
        if self.index.ntotal != len(self.chunks):
            raise ValueError('Stage 3 FAISS index and chunk metadata have different sizes')
        # The app's claim parser accepts C1-style references. Keep the original
        # persistent chunk ID alongside this per-load citation ID.
        self.chunks = [
            {**row, 'source_chunk_id': row.get('chunk_id'), 'chunk_id': f'C{i + 1}'}
            for i, row in enumerate(self.chunks)
        ]

    def search(self, query, k=5, scheme_id=None):
        import numpy as np
        vector = np.ascontiguousarray(
            self.model.encode([query], normalize_embeddings=True), dtype='float32'
        )
        search_count=len(self.chunks) if scheme_id else min(k, len(self.chunks))
        scores, ids = self.index.search(vector, search_count)
        return [
            {**self.chunks[i], 'similarity': float(score)}
            for score, i in zip(scores[0], ids[0])
            if i >= 0 and (not scheme_id or self.chunks[i].get('scheme_id')==scheme_id)
        ][:k]

    def similarity(self, a, b):
        vectors = self.model.encode([a, b], normalize_embeddings=True)
        return float(vectors[0] @ vectors[1])
