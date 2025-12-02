"""
Test specific queries for d500 SDR17 Bogen to find optimal query strategy.
"""

import os
from dotenv import load_dotenv
from openai import OpenAI
from pinecone import Pinecone

load_dotenv()


def init_clients():
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index = pc.Index(host=os.getenv("PINECONE_INDEX_HOST"))
    openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return pc, index, openai_client


def get_embedding(openai_client, text: str):
    response = openai_client.embeddings.create(
        input=text, model="text-embedding-3-large"
    )
    return response.data[0].embedding


def test_query(index, openai_client, pc, query: str, target_sku: str = "115091517", top_k: int = 50):
    """Test a query and check if target SKU is found."""
    embedding = get_embedding(openai_client, query)

    # Stage 1: Vector search
    results = index.query(
        namespace="default",
        vector=embedding,
        top_k=top_k,
        include_metadata=True,
    )

    # Check for target SKU in initial results
    initial_position = -1
    initial_score = 0
    for i, match in enumerate(results.matches):
        text = match.metadata.get('text', '') if match.metadata else ''
        if target_sku in text:
            initial_position = i + 1
            initial_score = match.score
            break

    # Stage 2: Rerank
    documents = []
    for match in results.matches:
        doc = {"id": match.id}
        if match.metadata:
            doc.update(match.metadata)
        documents.append(doc)

    valid_docs = [doc for doc in documents if "text" in doc]

    ranked_results = pc.inference.rerank(
        model="cohere-rerank-3.5",
        query=query,
        documents=valid_docs,
        top_n=15,
        rank_fields=["text"],
        return_documents=True,
    )

    # Check for target SKU in reranked results
    rerank_position = -1
    rerank_score = 0
    for i, item in enumerate(ranked_results.data):
        doc_dict = item.document.to_dict()
        text = doc_dict.get('text', '')
        if target_sku in text:
            rerank_position = i + 1
            rerank_score = item.score
            break

    return {
        'query': query,
        'initial_position': initial_position,
        'initial_score': initial_score,
        'rerank_position': rerank_position,
        'rerank_score': rerank_score,
    }


def main():
    pc, index, openai_client = init_clients()

    target_sku = "115091517"  # d500 SDR17 Bogen

    # Test various query formulations for d500
    queries = [
        # Best performers from general test (no dimension)
        "GBE SDR17 kurz 90 Grad",
        "Bogen 90 Grad PE100 SDR17 kurz",
        "Bogen 90° PE 100 SDR 17 kurz",

        # With dimension d500
        "Bogen 90 PE SDR17 d500 kurz",
        "GBE-SDR17 d500 Bogen 90",
        "PE 100 SDR 17 Bogen 90 kurz d500",
        "Bogen 90° PE 100 SDR 17 d500",
        "GBE SDR17 d500",
        "GBE17500",  # Commercial code
        "Spritzguss Bogen 90 SDR17 d500",
        "PE-HD Bogen d500 PN10 SDR17",
        "formgespritzt Bogen SDR 17 d500",

        # Product code
        "PE 11.94.517 d500",
        "PE 11.94.517",

        # Typical RFP-style queries (what agent might use)
        "PE-HD Bogen da 500 PN10",
        "Bogen PE d500 Stumpfschweißen",
        "PE Bogen 90° d500 kurz SDR17",

        # Direct SKU (baseline - expected to be bad)
        "115091517",
    ]

    print("=" * 100)
    print(f"QUERY TEST FOR SKU {target_sku} (GBE17500 - Bogen 90° PE 100 SDR 17 d500)")
    print("=" * 100)
    print(f"{'Query':<55} | {'Initial':<12} | {'Rerank':<12}")
    print(f"{'':55} | {'Pos / Score':<12} | {'Pos / Score':<12}")
    print("-" * 100)

    results = []
    for query in queries:
        result = test_query(index, openai_client, pc, query, target_sku)
        results.append(result)

        init_pos = f"{result['initial_position']}" if result['initial_position'] > 0 else "N/A"
        init_score = f"{result['initial_score']:.3f}" if result['initial_score'] > 0 else ""
        rerank_pos = f"{result['rerank_position']}" if result['rerank_position'] > 0 else "N/A"
        rerank_score = f"{result['rerank_score']:.3f}" if result['rerank_score'] > 0 else ""

        init_str = f"{init_pos} / {init_score}" if init_score else init_pos
        rerank_str = f"{rerank_pos} / {rerank_score}" if rerank_score else rerank_pos

        print(f"{query:<55} | {init_str:<12} | {rerank_str:<12}")

    # Find best queries
    print("\n" + "=" * 100)
    print("BEST QUERIES (sorted by rerank position)")
    print("=" * 100)

    found_results = [r for r in results if r['rerank_position'] > 0]
    found_results.sort(key=lambda x: (x['rerank_position'], -x['rerank_score']))

    for i, r in enumerate(found_results[:10], 1):
        print(f"{i}. \"{r['query']}\"")
        print(f"   Rerank: Position {r['rerank_position']}, Score {r['rerank_score']:.4f}")
        print(f"   Initial: Position {r['initial_position']}, Score {r['initial_score']:.4f}")
        print()


if __name__ == "__main__":
    main()
