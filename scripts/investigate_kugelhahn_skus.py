"""
Investigate why Kugelhahn PP-H searches return wrong SKUs.
Incorrect: 127447071063 (VKD DualBlock PP-H, PE-LS-Stutzen)
Correct: 127447030063 (should be Kugelhahn with Verschraubungen)

The difference: 071 vs 030 in the SKU
"""

import os
from dotenv import load_dotenv
from openai import OpenAI
from pinecone import Pinecone

load_dotenv()


def init_clients():
    """Initialize Pinecone and OpenAI clients."""
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index = pc.Index(host=os.getenv("PINECONE_INDEX_HOST"))
    openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    return pc, index, openai_client


def get_embedding(openai_client, text: str):
    """Get embedding for text."""
    response = openai_client.embeddings.create(
        input=text, model="text-embedding-3-large"
    )
    return response.data[0].embedding


def scan_for_sku_pattern(index, sku_pattern: str, chunk_prefix: str = "Aliaxis_Industrie_Katalog_2025_chunk_"):
    """Scan all chunks to find SKUs matching a pattern."""
    print(f"\n{'='*80}")
    print(f"SCANNING FOR SKU PATTERN: {sku_pattern}")
    print('='*80)

    found_chunks = []
    batch_size = 100

    for start in range(0, 300, batch_size):
        chunk_ids = [f"{chunk_prefix}{i}" for i in range(start, start + batch_size)]

        try:
            result = index.fetch(ids=chunk_ids, namespace="default")

            for chunk_id, vec in result.vectors.items():
                text = vec.metadata.get('text', '') if vec.metadata else ''
                if sku_pattern in text:
                    found_chunks.append({
                        'id': chunk_id,
                        'text': text
                    })
                    print(f"\n*** FOUND in {chunk_id} ***")
                    # Show context
                    idx = text.find(sku_pattern)
                    start_idx = max(0, idx - 100)
                    end_idx = min(len(text), idx + 200)
                    print(f"Context: ...{text[start_idx:end_idx]}...")
        except Exception as e:
            print(f"Error fetching batch starting at {start}: {e}")

    print(f"\nTotal chunks containing pattern: {len(found_chunks)}")
    return found_chunks


def search_with_query(index, openai_client, pc, query: str, top_k: int = 30, top_n: int = 5):
    """Search and rerank for a specific query."""
    print(f"\n{'='*80}")
    print(f"SEARCHING: {query}")
    print('='*80)

    embedding = get_embedding(openai_client, query)
    results = index.query(
        namespace="default",
        vector=embedding,
        top_k=top_k,
        include_metadata=True,
    )

    # Prepare for reranking
    documents = []
    for match in results.matches:
        doc = {"id": match.id}
        if match.metadata:
            doc.update(match.metadata)
        documents.append(doc)

    valid_docs = [doc for doc in documents if "text" in doc]

    # Rerank
    ranked_results = pc.inference.rerank(
        model="cohere-rerank-3.5",
        query=query,
        documents=valid_docs,
        top_n=top_n,
        rank_fields=["text"],
        return_documents=True,
    )

    print(f"\nTop {top_n} reranked results:")
    for idx, item in enumerate(ranked_results.data, 1):
        doc_dict = item.document.to_dict()
        text = doc_dict.get('text', '')[:300]
        print(f"\n--- Result {idx} (Score: {item.score:.4f}) ---")
        print(f"ID: {doc_dict.get('id', 'N/A')}")
        print(f"Text preview: {text}...")

        # Check for specific SKUs
        for sku in ['127447030', '127447071', 'Verschraubung', 'PE-LS-Stutzen', 'Stumpfschweißen']:
            if sku in text:
                print(f"  >>> Contains: {sku}")

    return ranked_results


def compare_wrong_vs_correct_skus(index):
    """Compare what's indexed for wrong vs correct SKUs."""
    print(f"\n{'='*80}")
    print("COMPARING WRONG vs CORRECT SKUs")
    print('='*80)

    # Wrong SKUs being returned
    wrong_skus = [
        "127447071063",  # d63
        "127447071050",  # d50
        "127447071040",  # d40
        "127447071032",  # d32
        "127447071025",  # d25
    ]

    # Correct SKUs that should be returned
    correct_skus = [
        "127447030063",  # d63
        "127447030050",  # d50
        "127447030040",  # d40
        "127447030032",  # d32
        "127447030025",  # d25
    ]

    print("\n--- WRONG SKUs (currently being returned) ---")
    for sku in wrong_skus:
        chunks = scan_for_sku_pattern(index, sku)
        if chunks:
            for chunk in chunks:
                print(f"\nFull text for {sku}:")
                print(chunk['text'][:1000])

    print("\n\n--- CORRECT SKUs (should be returned) ---")
    for sku in correct_skus:
        chunks = scan_for_sku_pattern(index, sku)
        if chunks:
            for chunk in chunks:
                print(f"\nFull text for {sku}:")
                print(chunk['text'][:1000])


def test_rfp_style_queries(index, openai_client, pc):
    """Test queries that mimic what the RFP extraction would use."""
    print(f"\n{'='*80}")
    print("TESTING RFP-STYLE QUERIES")
    print('='*80)

    # These are the RFP requirements that should match
    rfp_queries = [
        # From position 01.03.0480
        "Kugelhahn PP-H mit beidseitigen Verschraubungen Einlegeteile PE Stumpfschweißen PN 10 PTFE DN 50 da 63",
        # Simpler versions
        "Kugelhahn PP-H Verschraubungen Stumpfschweißen DN 50 d63",
        "VKD PP-H Verschraubung Stumpfschweißen d63",
        # Product family approach
        "VKD DualBlock PP-H Verschraubung",
        "VKD Kugelhahn PP-H Stumpfschweißen",
        # Connection type focus
        "PP-H Kugelhahn beidseitige Verschraubungen PE Einlegeteile",
    ]

    for query in rfp_queries:
        search_with_query(index, openai_client, pc, query, top_k=30, top_n=3)


def analyze_product_variants(index, chunk_prefix: str = "Aliaxis_Industrie_Katalog_2025_chunk_"):
    """Analyze all VKD DualBlock product variants in the catalogue."""
    print(f"\n{'='*80}")
    print("ANALYZING VKD DUALBLOCK PRODUCT VARIANTS")
    print('='*80)

    batch_size = 100
    vkd_chunks = []

    for start in range(0, 300, batch_size):
        chunk_ids = [f"{chunk_prefix}{i}" for i in range(start, start + batch_size)]

        try:
            result = index.fetch(ids=chunk_ids, namespace="default")

            for chunk_id, vec in result.vectors.items():
                text = vec.metadata.get('text', '') if vec.metadata else ''
                if 'VKD' in text and 'PP-H' in text:
                    vkd_chunks.append({
                        'id': chunk_id,
                        'text': text
                    })
        except Exception as e:
            print(f"Error: {e}")

    print(f"\nFound {len(vkd_chunks)} chunks with VKD PP-H")

    for chunk in vkd_chunks:
        print(f"\n--- {chunk['id']} ---")
        text = chunk['text']

        # Extract connection types mentioned
        connection_types = []
        if 'Verschraubung' in text:
            connection_types.append('Verschraubung')
        if 'PE-LS-Stutzen' in text:
            connection_types.append('PE-LS-Stutzen')
        if 'Stumpfschweißen' in text or 'Stumpfschweissen' in text:
            connection_types.append('Stumpfschweißen')
        if 'Klebemuffe' in text:
            connection_types.append('Klebemuffe')
        if 'Innengewinde' in text:
            connection_types.append('Innengewinde')
        if 'Außengewinde' in text:
            connection_types.append('Außengewinde')

        print(f"Connection types: {connection_types}")
        print(f"Text preview: {text[:500]}...")

        # Extract any SKU patterns
        import re
        skus = re.findall(r'127447\d{6}', text)
        if skus:
            print(f"SKUs found: {set(skus)}")


def main():
    pc, index, openai_client = init_clients()

    # 1. Compare what's indexed for wrong vs correct SKUs
    compare_wrong_vs_correct_skus(index)

    # 2. Analyze all VKD product variants
    analyze_product_variants(index)

    # 3. Test RFP-style queries to understand why wrong results come up
    test_rfp_style_queries(index, openai_client, pc)


if __name__ == "__main__":
    main()
