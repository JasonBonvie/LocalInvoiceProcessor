"""
Check the full content of chunk 68 to see where the d500 SKU is located.
"""

import os
from dotenv import load_dotenv
from pinecone import Pinecone

load_dotenv()


def main():
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    index = pc.Index(host=os.getenv("PINECONE_INDEX_HOST"))

    chunk_id = "Aliaxis_Industrie_Katalog_2025_chunk_68"
    result = index.fetch(ids=[chunk_id], namespace="default")

    if result.vectors and chunk_id in result.vectors:
        vec = result.vectors[chunk_id]
        text = vec.metadata.get('text', '') if vec.metadata else ''

        print(f"Full text length: {len(text)} characters")
        print("=" * 80)
        print("FULL TEXT:")
        print("=" * 80)
        print(text)

        # Find where specific strings appear
        print("\n" + "=" * 80)
        print("STRING POSITIONS:")
        print("=" * 80)

        searches = [
            "115091517",
            "PE 11.94.517",
            "GBE-SDR17",
            "d500",
            "SDR 17",
            "SDR 11",
        ]

        for s in searches:
            pos = text.find(s)
            if pos >= 0:
                print(f"'{s}' found at character position: {pos}")
            else:
                print(f"'{s}' NOT FOUND")


if __name__ == "__main__":
    main()
