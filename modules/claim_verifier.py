class NLIVerifier:
    def __init__(self,threshold=.8):
        from transformers import pipeline
        self.model=pipeline('text-classification',model='MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli',top_k=None); self.threshold=threshold
    def _label(self,p):
        by_label={x['label'].lower():float(x['score']) for x in p}
        aliases={'entailment':'supported','contradiction':'contradicted','neutral':'insufficient evidence'}
        scores={aliases[k]:v for k,v in by_label.items() if k in aliases}
        if not scores:
            return 'Insufficient evidence',0.0
        best=max(scores,key=scores.get)
        if scores[best] < self.threshold:
            return 'Insufficient evidence',scores[best]
        labels={'supported':'Supported','contradicted':'Contradicted','insufficient evidence':'Insufficient evidence'}
        return labels[best],scores[best]

    def pair_many(self,claim,evidence_texts):
        """Score one claim against several passages in a single model call."""
        if not evidence_texts: return []
        outputs=self.model(
            [{'text':text,'text_pair':claim} for text in evidence_texts],
            truncation=True,
        )
        if len(evidence_texts)==1 and outputs and isinstance(outputs[0],dict):
            outputs=[outputs]
        if len(outputs)!=len(evidence_texts):
            raise ValueError('NLI model returned an unexpected batch size')
        return [self._label(row[0] if row and isinstance(row[0],list) else row) for row in outputs]

    def pair(self,claim,evidence):
        return self.pair_many(claim,[evidence])[0]

class LocalVerifier:
    """Exact match and curated contradiction baseline for offline smoke testing only."""
    def pair(self,claim,evidence):
        import re
        norm=lambda x: re.sub(r'[^a-z0-9 ]','',x.lower()).strip()
        if norm(claim) in norm(evidence): return 'Supported',1.0
        if 'aes' in claim.lower() and '512-bit block' in claim.lower() and '128-bit block' in evidence.lower(): return 'Contradicted',1.0
        return 'Insufficient evidence',0.0

def verify_claim(item,retriever,verifier,generation_evidence,k=5,scheme_id=None):
    claim=item['claim']
    retrieval_error=None
    try:
        evidence=retriever.search(claim,k,scheme_id=scheme_id) if scheme_id else retriever.search(claim,k)
    except Exception as exc:
        evidence=[]; retrieval_error=f'{type(exc).__name__}: {exc}'
    pairs=[]
    try:
        if hasattr(verifier,'pair_many'):
            judgments=verifier.pair_many(claim,[e['text'] for e in evidence])
        else:
            judgments=[verifier.pair(claim,e['text']) for e in evidence]
        if len(judgments)!=len(evidence): raise ValueError('Verifier returned an unexpected batch size')
        errors=[None]*len(evidence)
    except Exception as exc:
        judgments=[('Insufficient evidence',0.0)]*len(evidence)
        errors=[f'{type(exc).__name__}: {exc}']*len(evidence)
    for e,(label,score),error in zip(evidence,judgments,errors):
        if error: e={**e,'nli_error':error}
        pairs.append({**e,'label':label,'confidence':score})
    supported=[e for e in pairs if e['label']=='Supported']; contradicted=[e for e in pairs if e['label']=='Contradicted']
    conflict=bool(supported and contradicted)
    label='Conflicting evidence' if conflict else 'Supported' if supported else 'Contradicted' if contradicted else 'Insufficient evidence'
    cited=[e for e in generation_evidence if e.get('chunk_id') in item.get('citations',[])]
    try:
        if hasattr(verifier,'pair_many'):
            citation_judgments=verifier.pair_many(claim,[e['text'] for e in cited])
        else:
            citation_judgments=[verifier.pair(claim,e['text']) for e in cited]
        citation_labels=[label for label,_ in citation_judgments]
    except Exception:
        citation_labels=['Insufficient evidence']*len(cited)
    valid=any(x=='Supported' for x in citation_labels)
    cited_ids=set(item.get('citations',[])); available_ids={e.get('chunk_id') for e in generation_evidence}
    citation_status=('missing' if not cited_ids else 'invalid_reference' if cited_ids-available_ids else 'valid' if valid else 'unsupported')
    return {**item,'label':label,'conflict':conflict,'evidence':pairs,'citation_valid':valid,
            'citation_status':citation_status,'citation_evidence':cited,'retrieval_error':retrieval_error}
