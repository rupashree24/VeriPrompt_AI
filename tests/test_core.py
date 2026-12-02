from main import Engine
from modules.preprocessing import create_chunks
from modules.evaluation import metrics

def test_demo():
    r=Engine(True,'tests/fixtures').run('What is AES?','Evidence-constrained RAG')
    assert [c['label'] for c in r['claims']]==['Supported','Contradicted','Insufficient evidence']; assert r['metrics']['claim_count']==3

def test_demo_defaults_to_offline_fixture():
    r=Engine(True).run('What is AES?','Evidence-constrained RAG')
    assert r['demo'] is True
    assert r['retrieved_evidence'][0]['source']=='fixture.txt'

def test_empty(): assert metrics([])['faithfulness'] is None

def test_chunking(): assert len(create_chunks([{'text':'a b c d e','source':'x','page':1}],3,1))==2
