
from stage3_pipeline.build_index import search


def main():
    while True:
        query = input("\nEnter your question (or 'exit'): ")
        if query.strip().lower() == "exit":
            return
        for i, result in enumerate(search(query, k=5), 1):
            print(f"\n{'=' * 60}\nResult {i}\nScheme: {result['scheme_name']}\nPage: {result['page']}\nSource: {result['source_url']}\n{result['text']}")


if __name__ == "__main__":
    main()
