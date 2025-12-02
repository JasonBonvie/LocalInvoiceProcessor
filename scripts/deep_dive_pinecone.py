"""
Deep dive investigation into Pinecone index to find SKU 115091517 and understand index structure.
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


def search_for_sku(index, openai_client, sku: str, top_k: int = 500):
    """Search for a specific SKU in the index."""
    print(f"\n{'='*80}")
    print(f"SEARCHING FOR SKU: {sku}")
    print('='*80)

    # Direct SKU search
    query_embedding = get_embedding(openai_client, sku)
    results = index.query(
        namespace="default",
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
    )

    found = []
    for match in results.matches:
        text = match.metadata.get('text', '') if match.metadata else ''
        if sku in text:
            found.append({
                'id': match.id,
                'score': match.score,
                'text': text
            })

    print(f"Total results: {len(results.matches)}")
    print(f"Found SKU '{sku}' in text: {len(found)}")

    if found:
        for item in found:
            print(f"\n--- {item['id']} (score: {item['score']:.6f}) ---")
            # Show context around SKU
            idx = item['text'].find(sku)
            start = max(0, idx - 200)
            end = min(len(item['text']), idx + 300)
            print(f"Context: ...{item['text'][start:end]}...")

    return found


def scan_all_chunks_for_sku(index, sku: str, chunk_prefix: str = "Aliaxis_Industrie_Katalog_2025_chunk_"):
    """Scan all chunks directly by ID to find the SKU."""
    print(f"\n{'='*80}")
    print(f"SCANNING ALL CHUNKS FOR SKU: {sku}")
    print('='*80)

    found_chunks = []
    batch_size = 100

    # Scan chunks 0-300 in batches
    for start in range(0, 300, batch_size):
        chunk_ids = [f"{chunk_prefix}{i}" for i in range(start, start + batch_size)]

        try:
            result = index.fetch(ids=chunk_ids, namespace="default")

            for chunk_id, vec in result.vectors.items():
                text = vec.metadata.get('text', '') if vec.metadata else ''
                if sku in text:
                    found_chunks.append({
                        'id': chunk_id,
                        'text': text
                    })
                    print(f"\n*** FOUND in {chunk_id} ***")
        except Exception as e:
            print(f"Error fetching batch starting at {start}: {e}")

    print(f"\nTotal chunks containing SKU: {len(found_chunks)}")
    return found_chunks


def analyze_chunk_content(index, chunk_id: str):
    """Analyze the full content of a specific chunk."""
    print(f"\n{'='*80}")
    print(f"ANALYZING CHUNK: {chunk_id}")
    print('='*80)

    try:
        result = index.fetch(ids=[chunk_id], namespace="default")
        if result.vectors and chunk_id in result.vectors:
            vec = result.vectors[chunk_id]
            metadata = vec.metadata if vec.metadata else {}

            print(f"\nMetadata keys: {list(metadata.keys())}")
            for key, value in metadata.items():
                if key == 'text':
                    print(f"\n--- FULL TEXT ---")
                    print(value)
                    print(f"\n--- TEXT LENGTH: {len(value)} chars ---")
                else:
                    print(f"{key}: {value}")
            return metadata
        else:
            print(f"Chunk {chunk_id} not found")
            return None
    except Exception as e:
        print(f"Error: {e}")
        return None


def test_various_queries_for_product(index, openai_client, pc, top_k: int = 100):
    """Test different query formulations to find SDR17 Bogen products."""
    print(f"\n{'='*80}")
    print("TESTING VARIOUS QUERY FORMULATIONS FOR SDR17 BOGEN")
    print('='*80)

    queries = [
        # Direct SKU
        "115091517",
        # Product code variations
        "PE 11.94.517",
        "11.94.517",
        # Product name variations
        "Bogen 90° PE 100 SDR 17 kurz",
        "GBE-SDR17 Bogen 90",
        "Spritzguss-Segmentbogen 90° SDR 17",
        # German technical terms
        "Spritzguss Segmentbogen PE 100 SDR17",
        "Bogen 90 Grad PE100 SDR17 kurz",
        # Combination queries
        "SDR17 Bogen d160 PE100",
        "GBE SDR17 kurz 90 Grad",
        # Table header context
        "GBE-SDR17 Bezeichnung d mm Bestellnummer",
    ]

    for query in queries:
        embedding = get_embedding(openai_client, query)
        results = index.query(
            namespace="default",
            vector=embedding,
            top_k=top_k,
            include_metadata=True,
        )

        # Check if SKU 115091517 is in results
        sku_found = False
        sku_position = -1
        for i, match in enumerate(results.matches):
            text = match.metadata.get('text', '') if match.metadata else ''
            if '115091517' in text:
                sku_found = True
                sku_position = i + 1
                break

        status = f"✓ Found at position {sku_position}" if sku_found else "✗ Not found in top {top_k}"
        print(f"\nQuery: '{query}'")
        print(f"  {status}")
        if sku_found and sku_position > 0:
            match = results.matches[sku_position - 1]
            print(f"  Score: {match.score:.6f}")


def get_index_stats(pc, index):
    """Get statistics about the Pinecone index."""
    print(f"\n{'='*80}")
    print("INDEX STATISTICS")
    print('='*80)

    stats = index.describe_index_stats()
    print(f"Total vectors: {stats.total_vector_count}")
    print(f"Namespaces: {stats.namespaces}")

    return stats


def sample_random_chunks(index, chunk_prefix: str = "Aliaxis_Industrie_Katalog_2025_chunk_", samples: list = None):
    """Sample some chunks to understand the data structure."""
    print(f"\n{'='*80}")
    print("SAMPLING CHUNKS TO UNDERSTAND STRUCTURE")
    print('='*80)

    if samples is None:
        samples = [0, 10, 50, 70, 75, 80, 100, 150]

    for i in samples:
        chunk_id = f"{chunk_prefix}{i}"
        try:
            result = index.fetch(ids=[chunk_id], namespace="default")
            if result.vectors and chunk_id in result.vectors:
                vec = result.vectors[chunk_id]
                text = vec.metadata.get('text', '')[:500] if vec.metadata else 'No text'
                print(f"\n--- {chunk_id} ---")
                print(f"Text preview: {text}...")

                # Check for key terms
                if 'SDR' in text:
                    print(f"  Contains: SDR")
                if 'Bogen' in text:
                    print(f"  Contains: Bogen")
                if 'GBE' in text:
                    print(f"  Contains: GBE")
        except Exception as e:
            print(f"{chunk_id}: Error - {e}")


def main():
    pc, index, openai_client = init_clients()

    # 1. Get index stats
    get_index_stats(pc, index)

    # 2. Search for the specific SKU
    search_for_sku(index, openai_client, "115091517", top_k=500)

    # 3. Scan ALL chunks directly to find the SKU
    found_chunks = scan_all_chunks_for_sku(index, "115091517")

    # 4. If found, analyze those specific chunks
    if found_chunks:
        for chunk in found_chunks:
            analyze_chunk_content(index, chunk['id'])

    # 5. Test various query formulations
    test_various_queries_for_product(index, openai_client, pc)

    # 6. Sample chunks to understand structure
    sample_random_chunks(index)


if __name__ == "__main__":
    main()
