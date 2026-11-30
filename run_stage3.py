import argparse,json
from stage3_pipeline import clean_documents,resolve_documents,extract_schemes,build_dataset,build_index,validate_kb
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--demo',action='store_true'); p.add_argument('--historical',action='store_true'); p.add_argument('--llm',action='store_true'); p.add_argument('--skip-index',action='store_true'); a=p.parse_args()
    clean_documents.run(); resolve_documents.run(a.historical,a.demo); extract_schemes.run(a.llm); build_dataset.run()
    if not a.skip_index: build_index.run()
    print(json.dumps(validate_kb.run(not a.skip_index),indent=2))
