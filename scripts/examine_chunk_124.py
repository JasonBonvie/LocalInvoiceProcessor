"""
Examine chunk 124 in detail to understand the product layout.
"""

import os
from dotenv import load_dotenv
from pinecone import Pinecone

load_dotenv()


def main():
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index = pc.Index(host=os.getenv("PINECONE_INDEX_HOST"))

    result = index.fetch(ids=["Aliaxis_Industrie_Katalog_2025_chunk_124"], namespace="default")

    if result.vectors:
        text = result.vectors["Aliaxis_Industrie_Katalog_2025_chunk_124"].metadata.get('text', '')
        print("="*80)
        print("CHUNK 124 FULL TEXT:")
        print("="*80)
        print(text)
        print("\n\n")
        print("="*80)
        print("KEY SECTIONS ANALYSIS:")
        print("="*80)

        # Find sections
        sections = text.split('\n\n')
        for i, section in enumerate(sections):
            if 'VKDBM' in section or 'VKDBEM' in section or '27.447' in section:
                print(f"\n--- Section {i} ---")
                print(section[:500])


if __name__ == "__main__":
    main()
