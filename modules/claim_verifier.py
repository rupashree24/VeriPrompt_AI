class NLIVerifier:
    def __init__(self,threshold=.8):
        from transformers import pipeline
        self.model=pipeline('text-classification',model='MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli',top_k=None); self.threshold=threshold
    def pair(self,claim,evidence):
        p=self.model({'text':evidence,'text_pair':claim},truncation=True)
        if p and isinstance(p[0],list): p=p[0]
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

class LocalVerifier:
    """Exact match and curated contradiction baseline for offline smoke testing only."""
    def pair(self,claim,evidence):
        import re
        norm=lambda x: re.sub(r'[^a-z0-9 ]','',x.lower()).strip()
        if norm(claim) in norm(evidence): return 'Supported',1.0
        if 'aes' in claim.lower() and '512-bit block' in claim.lower() and '128-bit block' in evidence.lower(): return 'Contradicted',1.0
        return 'Insufficient evidence',0.0

def verify_claim(item,retriever,verifier,generation_evidence,k=5):
    claim=item['claim']
    retrieval_error=None
    try:
        evidence=retriever.search(claim,k)
    except Exception as exc:
        evidence=[]; retrieval_error=f'{type(exc).__name__}: {exc}'
    pairs=[]
    for e in evidence:
        try:
            label,score=verifier.pair(claim,e['text'])
        except Exception as exc:
            label,score='Insufficient evidence',0.0
            e={**e,'nli_error':f'{type(exc).__name__}: {exc}'}
        pairs.append({**e,'label':label,'confidence':score})
    supported=[e for e in pairs if e['label']=='Supported']; contradicted=[e for e in pairs if e['label']=='Contradicted']
    conflict=bool(supported and contradicted)
    label='Conflicting evidence' if conflict else 'Supported' if supported else 'Contradicted' if contradicted else 'Insufficient evidence'
    cited=[e for e in generation_evidence if e.get('chunk_id') in item.get('citations',[])]
    citation_labels=[]
    for e in cited:
        try: citation_labels.append(verifier.pair(claim,e['text'])[0])
        except Exception: citation_labels.append('Insufficient evidence')
    valid=any(x=='Supported' for x in citation_labels)
    cited_ids=set(item.get('citations',[])); available_ids={e.get('chunk_id') for e in generation_evidence}
    citation_status=('missing' if not cited_ids else 'invalid_reference' if cited_ids-available_ids else 'valid' if valid else 'unsupported')
    return {**item,'label':label,'conflict':conflict,'evidence':pairs,'citation_valid':valid,
            'citation_status':citation_status,'citation_evidence':cited,'retrieval_error':retrieval_error}
