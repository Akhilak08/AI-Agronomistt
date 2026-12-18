from rag.retriever import AgricultureRetriever

retriever = AgricultureRetriever()

queries = [
    "తెలంగాణలో వరి నారుమడిని ఎలా సిద్ధం చేయాలి?",
    "How should I prepare a rice nursery in Telangana?"
]

for question in queries:
    print("\n" + "=" * 70)
    print("QUESTION:", question)
    print("=" * 70)

    results = retriever.search(question, top_k=5)

    if not results:
        print("No results found.")
        continue

    for i, item in enumerate(results, 1):
        print(f"\n--- RESULT {i} ---")
        print("Source:", item.get("source"))
        print("Page:", item.get("page"))
        print("State:", item.get("state"))
        print("Crop:", item.get("crop"))
        print("Score:", item.get("score"))
        print("Text:", item.get("text", "")[:600])

print("\nRetrieval test completed.")
