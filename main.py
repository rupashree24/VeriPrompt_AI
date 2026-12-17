import argparse,json,time
from modules.preprocessing import load_documents,create_chunks
from modules.retriever import Retriever,LocalRetriever,Stage3Retriever
from modules.claim_verifier import NLIVerifier,LocalVerifier,verify_claim
from modules.claim_extractor import extract_claims,local_claims
from modules.prompts import STRATEGIES,RAG_STRATEGIES,generate_answer
from modules.evaluation import metrics,classification_metrics
from modules.hallucination import verify_answer

class Engine:
    def __init__(self,demo=False,folder=None,source_manifest=None,stage3=False,model_name=None,embedding_model='sentence-transformers/all-MiniLM-L6-v2',top_k=5,chunk_size=120,chunk_overlap=25,nli_threshold=.8):
        self.stage3=stage3
        self.top_k=top_k
        if stage3:
            import json
            from pathlib import Path
            from modules.llm import GeminiLLM
            generated=Path(__file__).resolve().parent/'data'/'stage3_generated'
            chunks=json.loads((generated/'chunks.json').read_text(encoding='utf-8'))
            if not chunks: raise ValueError('Stage 3 knowledge base has no chunks')
            chunks=[{**row,'source_chunk_id':row.get('chunk_id'),'chunk_id':f'C{i+1}'} for i,row in enumerate(chunks)]
            self.demo=demo
            if demo:
                self.retriever=LocalRetriever(chunks); self.verifier=LocalVerifier(); self.llm=None
            else:
                self.llm=GeminiLLM(model_name)
                self.retriever=Stage3Retriever(generated,embedding_model); self.verifier=NLIVerifier(threshold=nli_threshold)
            return
        if folder is None:
            folder='tests/fixtures' if demo else 'data/documents'
        self.demo=demo; chunks=create_chunks(load_documents(folder,source_manifest),size=chunk_size,overlap=chunk_overlap)
        if demo: self.retriever=LocalRetriever(chunks); self.verifier=LocalVerifier(); self.llm=None
        else:
            from modules.embeddings import build_index
            from modules.llm import GeminiLLM
            self.llm=GeminiLLM(model_name)
            self.retriever=Retriever(*build_index(chunks,model_name=embedding_model)); self.verifier=NLIVerifier(threshold=nli_threshold)
    def run(self,question,strategy,answer=None,references=None,demonstrations=None,progress_callback=None,fast_mode=False,scheme_id=None,template_overrides=None):
        def progress(message):
            if progress_callback: progress_callback(message)
        start=time.perf_counter(); before=self.llm.tokens if self.llm else 0
        retrieval_k=min(3,self.top_k) if fast_mode else self.top_k
        progress('Retrieving question evidence')
        evidence=self.retriever.search(question,retrieval_k,scheme_id=scheme_id) if scheme_id and self.stage3 else self.retriever.search(question,retrieval_k)
        supplied=evidence if strategy in RAG_STRATEGIES else []
        if answer is None:
            if self.demo and self.stage3:
                raise ValueError('Offline scheme mode needs an answer in the answer box; it cannot generate answers.')
            if self.demo: answer='AES uses a 128-bit block size. [C1]\nAES uses a 512-bit block size.\nAES is used by 90 percent of organizations.'
            else:
                progress('Generating an answer with Gemini')
                answer=generate_answer(self.llm,question,strategy,evidence,demonstrations,template_overrides)
        report=verify_answer(
            answer,self.retriever,self.verifier,supplied,
            llm=None if self.demo or fast_mode else self.llm,
            k=retrieval_k,
            progress_callback=progress_callback,
            scheme_id=scheme_id if self.stage3 else None,
        )
        claims=report['claims']
        progress('Calculating answer metrics')
        m=metrics(claims); m['answer_relevance']=self.retriever.similarity(question,answer); m['latency_seconds']=time.perf_counter()-start; m['tokens']=self.llm.tokens-before if self.llm else None
        m['answer_completeness']=sum(any(self.verifier.pair(r,c['claim'])[0]=='Supported' for c in claims) for r in references)/len(references) if references else None
        return dict(question=question,strategy=strategy,answer=answer,claims=claims,verification=report,metrics=m,demo=self.demo,generation_evidence=supplied,retrieved_evidence=evidence)
    def benchmark_verifier(self,rows):
        pred=[]
        for r in rows:
            label=verify_claim({'claim':r['claim'],'citations':[]},self.retriever,self.verifier,[])['label']
            pred.append(label)
        return classification_metrics([r['label'] for r in rows],pred)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--demo',action='store_true'); p.add_argument('--folder',default=None); p.add_argument('--question',default='What is AES?'); a=p.parse_args()
    print(json.dumps(Engine(a.demo,a.folder).run(a.question,STRATEGIES[4]),indent=2))
