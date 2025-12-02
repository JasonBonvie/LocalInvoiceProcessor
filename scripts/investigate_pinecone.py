"""
Script to investigate Pinecone index content for GBE17 (Bogen 90° SDR 17) products.

This script will:
1. Search for various queries related to GBE17 products
2. Use high top_k to see if products exist anywhere in the index
3. Display results with metadata to understand indexing
"""

import os
from dotenv import load_dotenv
from openai import OpenAI
from pinecone import Pinecone

# Load environment variables
load_dotenv()


def search_pinecone(query: str, top_k: int = 200) -> list:
    """
    Perform a vector search in Pinecone without reranking.
    Returns raw results to see what's actually in the index.
    """
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index = pc.Index(host=os.getenv("PINECONE_INDEX_HOST"))
    openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    # Generate embedding
    response = openai_client.embeddings.create(
        input=query, model="text-embedding-3-large"
    )
    query_embedding = response.data[0].embedding

    # Query Pinecone
    results = index.query(
        namespace="default",
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
    )

    return results.matches


def search_and_display(query: str, top_k: int = 200):
    """Search and display results with full details."""
    print(f"\n{'='*80}")
    print(f"QUERY: {query}")
    print(f"TOP_K: {top_k}")
    print('='*80)

    results = search_pinecone(query, top_k)

    # Look for SDR 17 products in results
    sdr17_results = []
    sdr11_results = []
    gbe_results = []

    for i, match in enumerate(results):
        text = match.metadata.get('text', '') if match.metadata else ''
        chunk_id = match.id
        score = match.score

        # Check for SDR 17
        if 'SDR 17' in text or 'SDR17' in text:
            sdr17_results.append((i, chunk_id, score, text[:300]))

        # Check for SDR 11
        if 'SDR 11' in text or 'SDR11' in text:
            sdr11_results.append((i, chunk_id, score, text[:300]))

        # Check for GBE17 or Bogen 90
        if 'GBE17' in text or 'GBE-SDR17' in text or ('Bogen 90' in text and 'SDR 17' in text):
            gbe_results.append((i, chunk_id, score, text[:500]))

    # Display statistics
    print(f"\nTotal results: {len(results)}")
    print(f"SDR 17 products found: {len(sdr17_results)}")
    print(f"SDR 11 products found: {len(sdr11_results)}")
    print(f"GBE17/Bogen 90 SDR 17 found: {len(gbe_results)}")

    # Display GBE17 results (most important)
    if gbe_results:
        print(f"\n{'='*40}")
        print("GBE17 / Bogen 90 SDR 17 MATCHES:")
        print('='*40)
        for pos, chunk_id, score, text_preview in gbe_results:
            print(f"\n[Position {pos}] {chunk_id}")
            print(f"Score: {score:.6f}")
            print(f"Text preview: {text_preview}...")

    # Display first 5 SDR 17 results
    if sdr17_results:
        print(f"\n{'='*40}")
        print(f"FIRST 5 SDR 17 MATCHES (of {len(sdr17_results)}):")
        print('='*40)
        for pos, chunk_id, score, text_preview in sdr17_results[:5]:
            print(f"\n[Position {pos}] {chunk_id}")
            print(f"Score: {score:.6f}")
            print(f"Text preview: {text_preview}...")

    # Display top 5 overall results
    print(f"\n{'='*40}")
    print("TOP 5 OVERALL RESULTS:")
    print('='*40)
    for i, match in enumerate(results[:5]):
        text = match.metadata.get('text', '')[:300] if match.metadata else 'No text'
        print(f"\n[{i}] {match.id}")
        print(f"Score: {match.score:.6f}")
        print(f"Text: {text}...")

    return {
        'total': len(results),
        'sdr17_count': len(sdr17_results),
        'sdr11_count': len(sdr11_results),
        'gbe17_count': len(gbe_results),
        'gbe17_results': gbe_results
    }


def main():
    """Run investigation queries."""
    queries = [
        # Specific GBE17 queries
        "GBE17 Bogen PE 100 SDR 17",
        "GBE-SDR17 Bogen 90",
        "PE 11.94.517 Bogen 90 SDR 17",

        # General Bogen SDR 17 queries
        "Bogen 90 PE 100 SDR 17 kurz formgespritzt",
        "PE-HD Bogen 90 Grad SDR 17",

        # Product family queries
        "113191517",  # Expected SKU for d=160 GBE17
        "11319",  # SKU pattern prefix

        # Broader queries
        "PE 100 SDR 17 kurz formgespritzt",
        "Schweißfitting PE SDR 17 Bogen",
    ]

    all_results = {}

    for query in queries:
        result = search_and_display(query, top_k=200)
        all_results[query] = result

    # Summary
    print("\n" + "="*80)
    print("INVESTIGATION SUMMARY")
    print("="*80)

    for query, result in all_results.items():
        print(f"\n{query[:50]}...")
        print(f"  Total: {result['total']}, SDR17: {result['sdr17_count']}, SDR11: {result['sdr11_count']}, GBE17: {result['gbe17_count']}")

    # Final verdict
    print("\n" + "="*80)
    print("CONCLUSION")
    print("="*80)

    total_gbe17 = sum(r['gbe17_count'] for r in all_results.values())
    if total_gbe17 > 0:
        print(f"GBE17 products FOUND in index ({total_gbe17} matches)")
        print("Issue: Products exist but may need higher top_k or better query formulation")
    else:
        print("GBE17 products NOT FOUND in any search")
        print("Issue: Products may not be indexed or indexed with different terminology")


if __name__ == "__main__":
    main()
