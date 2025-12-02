"""
Detailed investigation to find the exact chunk containing PE 11.94.517 (Bogen SDR 17)
"""

import os
from dotenv import load_dotenv
from openai import OpenAI
from pinecone import Pinecone

load_dotenv()


def search_and_analyze(query: str, top_k: int = 300):
    """Search and look for exact product codes."""
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index = pc.Index(host=os.getenv("PINECONE_INDEX_HOST"))
    openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    response = openai_client.embeddings.create(
        input=query, model="text-embedding-3-large"
    )
    query_embedding = response.data[0].embedding

    results = index.query(
        namespace="default",
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
    )

    print(f"\n{'='*80}")
    print(f"QUERY: {query}")
    print(f"TOP_K: {top_k}")
    print('='*80)

    # Look for specific patterns
    found_pe11_94_517 = []  # PE 11.94.517 = Bogen SDR 17
    found_gbe17 = []
    found_113191517 = []  # Expected SKU pattern

    for i, match in enumerate(results.matches):
        text = match.metadata.get('text', '') if match.metadata else ''
        chunk_id = match.id
        score = match.score

        # Look for the exact SDR 17 bogen product code
        if 'PE 11.94.517' in text or '11.94.517' in text:
            found_pe11_94_517.append((i, chunk_id, score, text))

        if 'GBE17' in text or 'GBE-SDR17' in text or 'GBE-17' in text:
            found_gbe17.append((i, chunk_id, score, text))

        if '113191517' in text or '11319' in text:
            found_113191517.append((i, chunk_id, score, text))

    print(f"\nTotal results: {len(results.matches)}")
    print(f"Found 'PE 11.94.517' (SDR17 Bogen code): {len(found_pe11_94_517)}")
    print(f"Found 'GBE17/GBE-SDR17' products: {len(found_gbe17)}")
    print(f"Found '113191517' SKU pattern: {len(found_113191517)}")

    # Show PE 11.94.517 matches
    if found_pe11_94_517:
        print(f"\n{'='*40}")
        print("PE 11.94.517 (SDR 17 BOGEN) MATCHES:")
        print('='*40)
        for pos, chunk_id, score, text in found_pe11_94_517:
            print(f"\n[Position {pos}] {chunk_id}")
            print(f"Score: {score:.6f}")
            print(f"Full text:\n{text[:2000]}...")
    else:
        print("\n!!! PE 11.94.517 NOT FOUND in results !!!")

    # Show GBE17 matches
    if found_gbe17:
        print(f"\n{'='*40}")
        print("GBE17/GBE-SDR17 MATCHES:")
        print('='*40)
        for pos, chunk_id, score, text in found_gbe17:
            print(f"\n[Position {pos}] {chunk_id}")
            print(f"Score: {score:.6f}")
            print(f"Text excerpt showing GBE17:")
            # Find and show context around GBE17
            idx = text.lower().find('gbe')
            if idx >= 0:
                start = max(0, idx - 100)
                end = min(len(text), idx + 200)
                print(f"...{text[start:end]}...")


def main():
    # Direct query for the exact product code
    queries = [
        "PE 11.94.517",
        "GBE-SDR17",
        "Bogen 90 SDR 17 kurz GBE17",
        "113191517",  # SKU
    ]

    for query in queries:
        search_and_analyze(query, top_k=300)

    # Also check what's in chunk_70 (between 69 and 71)
    print("\n" + "="*80)
    print("CHECKING SPECIFIC CHUNKS AROUND BOGEN PRODUCTS")
    print("="*80)

    # Let's do a scan for chunk_70 specifically
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index = pc.Index(host=os.getenv("PINECONE_INDEX_HOST"))

    # Check chunks 69-75
    for i in range(69, 85):
        chunk_id = f"Aliaxis_Industrie_Katalog_2025_chunk_{i}"
        try:
            result = index.fetch(ids=[chunk_id], namespace="default")
            if result.vectors and chunk_id in result.vectors:
                vec = result.vectors[chunk_id]
                text = vec.metadata.get('text', '')[:1000] if vec.metadata else 'No metadata'
                print(f"\n--- {chunk_id} ---")
                print(f"Text: {text}...")

                # Check for SDR 17 bogen
                if 'SDR 17' in text and 'Bogen' in text:
                    print("*** CONTAINS SDR 17 AND BOGEN ***")
                if 'PE 11.94.517' in text:
                    print("*** CONTAINS PE 11.94.517 (SDR 17 BOGEN CODE) ***")
        except Exception as e:
            print(f"{chunk_id}: Error - {e}")


if __name__ == "__main__":
    main()
