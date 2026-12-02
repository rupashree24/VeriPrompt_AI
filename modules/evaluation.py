from collections import Counter

def metrics(claims):
    n=len(claims); counts=Counter(c['label'] for c in claims)
    pct=lambda x:100*x/n if n else None
    cited=sum(bool(c['citations']) for c in claims); valid=sum(c['citation_valid'] for c in claims)
    return dict(claim_count=n,faithfulness=pct(counts['Supported']),
                hallucination=pct(counts['Contradicted']),
                unsupported_rate=pct(counts['Unsupported']),
                insufficient_evidence_rate=pct(counts['Insufficient evidence']),
                conflicting_evidence_rate=pct(counts['Conflicting evidence']),
                contradiction_rate=pct(counts['Contradicted']),
                citation_coverage=pct(cited),valid_citation_coverage=pct(valid),
                citation_precision=100*valid/cited if cited else None,abstention=int(n==0))

def classification_metrics(truth,pred):
    from sklearn.metrics import accuracy_score,precision_recall_fscore_support,confusion_matrix
    labels=['Supported','Unsupported','Contradicted','Insufficient evidence','Conflicting evidence']
    canonical={label.casefold():label for label in labels}
    def normalize(values):
        output=[]
        for value in values:
            key=str(value).strip().casefold()
            if key not in canonical:
                raise ValueError(f'Unknown verification label: {value}')
            output.append(canonical[key])
        return output
    truth=normalize(truth); pred=normalize(pred)
    if len(truth)!=len(pred) or not truth:
        raise ValueError('truth and pred must have the same nonzero length')
    p,r,f,_=precision_recall_fscore_support(truth,pred,labels=labels,average='macro',zero_division=0)
    per_precision,per_recall,per_f1,support=precision_recall_fscore_support(truth,pred,labels=labels,zero_division=0)
    return dict(accuracy=accuracy_score(truth,pred),precision=p,recall=r,macro_f1=f,labels=labels,
                per_class={label:{'precision':float(per_precision[i]),'recall':float(per_recall[i]),'f1':float(per_f1[i]),'support':int(support[i])} for i,label in enumerate(labels)},
                confusion_matrix=confusion_matrix(truth,pred,labels=labels).tolist())
