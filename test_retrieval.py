
from stage3_pipeline.build_index import search

while True:
    query = input("\nEnter your question: ")

    if query.lower() == "exit":
        break

    results = search(query, k=5)

    for i, result in enumerate(results, 1):
        print(f"\n{'=' * 60}")
        print(f"Result {i}")
        print(f"Scheme: {result['scheme_name']}")
        print(f"Similarity: {result['score']:.4f}")
        print(f"Source: {result['source_url']}")
        print(f"Page: {result['page']}")
        print(f"\nEvidence:\n{result['text']}")
