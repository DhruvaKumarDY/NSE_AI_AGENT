from rag import search_documents


query = "What is NIFTY 50?"

results = search_documents(
    query,
    n_results=3
)


print("\nRAG RESULTS")
print("=" * 60)


for i, document in enumerate(
    results,
    start=1
):

    print(f"\nResult {i}")
    print("-" * 60)
    print(document)