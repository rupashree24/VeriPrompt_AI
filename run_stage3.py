import argparse,json
from stage3_pipeline import clean_documents,resolve_documents,extract_schemes,build_dataset,build_index,validate_kb
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--demo',action='store_true'); p.add_argument('--historical',action='store_true'); p.add_argument('--llm',action='store_true'); p.add_argument('--skip-index',action='store_true'); p.add_argument('--chunk-size',type=int,default=120); p.add_argument('--chunk-overlap',type=int,default=25); p.add_argument('--embedding-model',default='sentence-transformers/all-MiniLM-L6-v2'); a=p.parse_args()
    clean_documents.run(); resolve_documents.run(a.historical,a.demo); extract_schemes.run(a.llm); build_dataset.run()
    if not a.skip_index: build_index.run(a.chunk_size,a.chunk_overlap,a.embedding_model)
    print(json.dumps(validate_kb.run(not a.skip_index),indent=2))
