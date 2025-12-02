"""
Test the actual Pinecone search tool to see what's being returned.
"""

import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from dotenv import load_dotenv
load_dotenv()

from aliaxis_rfp_generation.tools.pinecone_search_tool import PineconeSearchTool


def main():
    tool = PineconeSearchTool()

    # Test with query for d500 SDR17 Bogen
    queries = [
        "Bogen 90 PE SDR17 d500 kurz",
        "PE 11.94.517 d500",
        "GBE-SDR17 d500",
        "Bogen 90° PE 100 SDR 17 d500",
    ]

    for query in queries:
        print("=" * 80)
        print(f"QUERY: {query}")
        print("=" * 80)
        result = tool._run(query)
        print(result)
        print("\n")

        # Check if SKU 115091517 is in results
        if "115091517" in result:
            print("✓ SKU 115091517 FOUND in results!")
        else:
            print("✗ SKU 115091517 NOT FOUND in results")
        print("\n")


if __name__ == "__main__":
    main()
