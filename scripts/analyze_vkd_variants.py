"""
Deep analyze VKD DualBlock variants to understand the difference between
VKDBM (wrong) vs VKDBEM (correct).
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


def analyze_chunk(index, chunk_id: str):
    """Analyze a specific chunk in detail."""
    print(f"\n{'='*80}")
    print(f"ANALYZING CHUNK: {chunk_id}")
    print('='*80)

    try:
        result = index.fetch(ids=[chunk_id], namespace="default")
        if result.vectors and chunk_id in result.vectors:
            vec = result.vectors[chunk_id]
            text = vec.metadata.get('text', '') if vec.metadata else ''
            print(f"\n--- FULL TEXT ({len(text)} chars) ---")
            print(text)
            return text
        else:
            print(f"Chunk {chunk_id} not found")
            return None
    except Exception as e:
        print(f"Error: {e}")
        return None


def find_chunks_with_keyword(index, keyword: str, chunk_prefix: str = "Aliaxis_Industrie_Katalog_2025_chunk_"):
    """Find all chunks containing a keyword."""
    print(f"\n{'='*80}")
    print(f"FINDING CHUNKS WITH: {keyword}")
    print('='*80)

    found = []
    batch_size = 100

    for start in range(0, 300, batch_size):
        chunk_ids = [f"{chunk_prefix}{i}" for i in range(start, start + batch_size)]

        try:
            result = index.fetch(ids=chunk_ids, namespace="default")

            for chunk_id, vec in result.vectors.items():
                text = vec.metadata.get('text', '') if vec.metadata else ''
                if keyword in text:
                    found.append({
                        'id': chunk_id,
                        'text': text
                    })
        except Exception as e:
            print(f"Error: {e}")

    print(f"Found {len(found)} chunks with '{keyword}'")
    for item in found:
        print(f"  - {item['id']}")
    return found


def get_embedding(openai_client, text: str):
    """Get embedding for text."""
    response = openai_client.embeddings.create(
        input=text, model="text-embedding-3-large"
    )
    return response.data[0].embedding


def search_and_compare(index, openai_client, pc, queries: list):
    """Search with multiple queries and compare results."""
    print(f"\n{'='*80}")
    print("COMPARING SEARCH RESULTS")
    print('='*80)

    for query in queries:
        print(f"\n--- Query: {query} ---")
        embedding = get_embedding(openai_client, query)
        results = index.query(
            namespace="default",
            vector=embedding,
            top_k=30,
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
            top_n=5,
            rank_fields=["text"],
            return_documents=True,
        )

        for idx, item in enumerate(ranked_results.data, 1):
            doc_dict = item.document.to_dict()
            text = doc_dict.get('text', '')

            # Check for key indicators
            has_correct_sku = '127447030' in text
            has_wrong_sku = '127447071' in text
            has_vkdbem = 'VKDBEM' in text
            has_vkdbm = 'VKDBM' in text and 'VKDBEM' not in text
            has_pe_einlegeteile = 'PE-Einlegeteile' in text or 'Einlegeteile' in text
            has_verschraubung = 'Verschraubung' in text

            indicator = ""
            if has_correct_sku or has_vkdbem:
                indicator = " CORRECT"
            elif has_wrong_sku or has_vkdbm:
                indicator = " WRONG"

            print(f"  {idx}. {doc_dict.get('id')} (score: {item.score:.4f}){indicator}")
            if has_correct_sku:
                print(f"      Has 127447030xxx (correct)")
            if has_wrong_sku:
                print(f"      Has 127447071xxx (wrong)")
            if has_vkdbem:
                print(f"      Has VKDBEM (correct)")
            if has_vkdbm:
                print(f"      Has VKDBM without EM (wrong)")
            if has_pe_einlegeteile:
                print(f"      Has PE-Einlegeteile")
            if has_verschraubung:
                print(f"      Has Verschraubung")


def main():
    pc, index, openai_client = init_clients()

    # First, analyze chunk 125 which has the correct products
    analyze_chunk(index, "Aliaxis_Industrie_Katalog_2025_chunk_125")

    # Find all chunks with VKDBEM (correct product line)
    find_chunks_with_keyword(index, "VKDBEM")

    # Find the chunk with the product description header
    find_chunks_with_keyword(index, "PE-Einlegeteile zum Stumpfschweißen")
    find_chunks_with_keyword(index, "PE-Einlegeteile")
    find_chunks_with_keyword(index, "beidseitigen Verschraubungen")

    # Test different search queries - trying to distinguish VKDBEM from VKDBM
    queries = [
        # RFP-exact description
        "Kugelhahn PP-H mit beidseitigen Verschraubungen Einlegeteile aus PE zum Stumpfschweißen",

        # Focusing on PE-Einlegeteile (the key differentiator)
        "VKD DualBlock PP-H PE-Einlegeteile Stumpfschweißen d63",

        # Using the commercial code VKDBEM
        "VKDBEM PP-H d63 Stumpfschweißen",

        # Without the EM suffix (wrong)
        "VKDBM PP-H d63",

        # Trying to exclude PP-LS-Stutzen
        "VKD Kugelhahn PP-H Verschraubung PE Stumpfschweißen nicht PP-LS-Stutzen",

        # Dimension-focused with correct connection type
        "Kugelhahn PP-H DN 50 d63 PE Einlegeteile Stumpfschweißen PTFE",
    ]

    search_and_compare(index, openai_client, pc, queries)


if __name__ == "__main__":
    main()
