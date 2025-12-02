"""
Test script for generalized search verification strategy.

Tests that:
1. Correct chunks are returned from Pinecone for each product
2. The correct SKU can be found within the chunk
3. The product description matches the RFP requirement

Ground truth test cases from the plan:
- PP-H Kugelhahn with "PE zum Stumpfschweißen" → VKDBEM (127447030xxx)
- PVC-U Kugelhahn with "PVC-U zum kleben" → VEE series (121551xxx)
- PE-HD Bogen positions → GBE-SDR17 series (11xxxxx17)
"""

import os
import re
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI
from pinecone import Pinecone

load_dotenv()


@dataclass
class TestCase:
    """A test case for product matching."""
    position: str
    product_type: str
    correct_sku: str
    rfp_requirement: str
    expected_connection: str  # What to look for in product description
    reject_if: str  # What indicates wrong product


# Ground truth from the plan
KUGELHAHN_PP_TEST_CASES = [
    TestCase(
        position="01.03.0480",
        product_type="Kugelhahn PP-H d63",
        correct_sku="127447030063",
        rfp_requirement="Einlegeteile aus PE zum Stumpfschweißen",
        expected_connection="PE100-LS-Stutzen",
        reject_if="PP-LS-Stutzen"
    ),
    TestCase(
        position="01.03.0490",
        product_type="Kugelhahn PP-H d50",
        correct_sku="127447030050",
        rfp_requirement="wie vor (PE Stumpfschweißen)",
        expected_connection="PE100-LS-Stutzen",
        reject_if="PP-LS-Stutzen"
    ),
    TestCase(
        position="01.03.0500",
        product_type="Kugelhahn PP-H d40",
        correct_sku="127447030040",
        rfp_requirement="wie vor",
        expected_connection="PE100-LS-Stutzen",
        reject_if="PP-LS-Stutzen"
    ),
    TestCase(
        position="01.03.0510",
        product_type="Kugelhahn PP-H d32",
        correct_sku="127447030032",
        rfp_requirement="wie vor",
        expected_connection="PE100-LS-Stutzen",
        reject_if="PP-LS-Stutzen"
    ),
    TestCase(
        position="01.03.0520",
        product_type="Kugelhahn PP-H d25",
        correct_sku="127447030025",
        rfp_requirement="wie vor",
        expected_connection="PE100-LS-Stutzen",
        reject_if="PP-LS-Stutzen"
    ),
]

KUGELHAHN_PVC_TEST_CASES = [
    TestCase(
        position="01.03.0530",
        product_type="Kugelhahn PVC-U d63",
        correct_sku="121551020063",
        rfp_requirement="Einlegeteile aus PVC-U zum kleben",
        expected_connection="Klebemuffe",
        reject_if="Schweißmuffe"
    ),
    TestCase(
        position="01.03.0540",
        product_type="Kugelhahn PVC-U d50",
        correct_sku="121551020050",
        rfp_requirement="wie vor (PVC-U kleben)",
        expected_connection="Klebemuffe",
        reject_if="Schweißmuffe"
    ),
    TestCase(
        position="01.03.0550",
        product_type="Kugelhahn PVC-U d40",
        correct_sku="121551020040",
        rfp_requirement="wie vor",
        expected_connection="Klebemuffe",
        reject_if="Schweißmuffe"
    ),
]

PE_BOGEN_TEST_CASES = [
    TestCase(
        position="01.04.0160",
        product_type="PE-HD Bogen d500",
        correct_sku="115091517",
        rfp_requirement="PN10, formgespritzt, SDR17",
        expected_connection="GBE",
        reject_if="SBE"
    ),
    TestCase(
        position="01.04.0170",
        product_type="PE-HD Bogen d450",
        correct_sku="114591517",
        rfp_requirement="wie vor (PN10 → SDR17)",
        expected_connection="GBE",
        reject_if="SBE"
    ),
    TestCase(
        position="01.04.0180",
        product_type="PE-HD Bogen d400",
        correct_sku="114091517",
        rfp_requirement="wie vor",
        expected_connection="GBE",
        reject_if="SBE"
    ),
    TestCase(
        position="01.04.0190",
        product_type="PE-HD Bogen d355",
        correct_sku="113591517",
        rfp_requirement="wie vor",
        expected_connection="GBE",
        reject_if="SBE"
    ),
]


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


def search_pinecone(index, openai_client, pc, query: str, top_k: int = 30, top_n: int = 10):
    """Search Pinecone and rerank results."""
    embedding = get_embedding(openai_client, query)
    results = index.query(
        namespace="default",
        vector=embedding,
        top_k=top_k,
        include_metadata=True,
    )

    documents = []
    for match in results.matches:
        doc = {"id": match.id}
        if match.metadata:
            doc.update(match.metadata)
        documents.append(doc)

    valid_docs = [doc for doc in documents if "text" in doc]

    if not valid_docs:
        return []

    ranked_results = pc.inference.rerank(
        model="cohere-rerank-3.5",
        query=query,
        documents=valid_docs,
        top_n=top_n,
        rank_fields=["text"],
        return_documents=True,
    )

    return ranked_results.data


def test_chunk_contains_sku(chunk_text: str, sku: str) -> bool:
    """Check if chunk contains the expected SKU."""
    return sku in chunk_text


def test_description_match(chunk_text: str, expected: str, reject_if: str) -> dict:
    """Test if the chunk contains correct product description.

    Returns dict with:
    - found_expected: bool
    - found_reject: bool
    - correct_section_found: bool (expected AND NOT reject in same section)
    """
    found_expected = expected.lower() in chunk_text.lower()
    found_reject = reject_if.lower() in chunk_text.lower()

    return {
        "found_expected": found_expected,
        "found_reject": found_reject,
        "needs_section_scan": found_expected and found_reject
    }


def find_correct_section(chunk_text: str, expected: str, reject_if: str, target_sku: str) -> Optional[str]:
    """If chunk has multiple sections, find the one with correct connection type.

    Returns the SKU from the correct section, or None if not found.
    """
    # Split by section headers (e.g., "27.447.3X.1" patterns)
    sections = re.split(r'(27\.\d{3}\.\d+\.?\d*)', chunk_text)

    for i, section in enumerate(sections):
        # Check if this section has the expected connection type
        if expected.lower() in section.lower():
            # Verify it doesn't have the reject pattern in the same section
            if reject_if.lower() not in section.lower():
                # Look for SKUs in this section
                skus = re.findall(r'\b(\d{9,12})\b', section)
                if target_sku in skus:
                    return target_sku

    return None


def run_test_case(test_case: TestCase, index, openai_client, pc) -> dict:
    """Run a single test case and return results."""
    print(f"\n{'='*80}")
    print(f"Testing: {test_case.position} - {test_case.product_type}")
    print(f"Expected SKU: {test_case.correct_sku}")
    print(f"RFP: {test_case.rfp_requirement}")
    print('='*80)

    # Build search query based on product type
    if "Kugelhahn PP-H" in test_case.product_type:
        dimension = test_case.product_type.split('d')[1]
        query = f"VKD DualBlock PP-H PE-LS-Stutzen Stumpfschweißen d{dimension}"
    elif "Kugelhahn PVC-U" in test_case.product_type:
        dimension = test_case.product_type.split('d')[1]
        query = f"VEE Kugelhahn PVC-U Klebemuffe d{dimension}"
    elif "PE-HD Bogen" in test_case.product_type:
        dimension = test_case.product_type.split('d')[1]
        query = f"Bogen 90 PE SDR17 d{dimension} kurz formgespritzt"
    else:
        query = test_case.product_type

    print(f"Search query: {query}")

    results = search_pinecone(index, openai_client, pc, query)

    test_result = {
        "position": test_case.position,
        "product": test_case.product_type,
        "correct_sku": test_case.correct_sku,
        "sku_found_in_results": False,
        "description_match": None,
        "chunk_id": None,
        "chunk_rank": None,
        "passed": False
    }

    for rank, result in enumerate(results, 1):
        doc = result.document.to_dict()
        text = doc.get('text', '')

        # Check if this chunk contains our SKU
        if test_chunk_contains_sku(text, test_case.correct_sku):
            test_result["sku_found_in_results"] = True
            test_result["chunk_id"] = doc.get('id', 'unknown')
            test_result["chunk_rank"] = rank

            # Check description match
            desc_result = test_description_match(
                text,
                test_case.expected_connection,
                test_case.reject_if
            )
            test_result["description_match"] = desc_result

            print(f"\n✓ SKU {test_case.correct_sku} found in result #{rank}")
            print(f"  Chunk ID: {test_result['chunk_id']}")
            print(f"  Expected '{test_case.expected_connection}' found: {desc_result['found_expected']}")
            print(f"  Reject pattern '{test_case.reject_if}' found: {desc_result['found_reject']}")

            if desc_result['needs_section_scan']:
                print(f"  ⚠️  Chunk contains BOTH variants - section scanning needed!")
                # Try to find correct section
                correct_section_sku = find_correct_section(
                    text,
                    test_case.expected_connection,
                    test_case.reject_if,
                    test_case.correct_sku
                )
                if correct_section_sku:
                    print(f"  ✓ Found correct section with SKU {correct_section_sku}")
                    test_result["passed"] = True
                else:
                    print(f"  ✗ Could not isolate correct section")
            elif desc_result['found_expected'] and not desc_result['found_reject']:
                print(f"  ✓ Description verification passed")
                test_result["passed"] = True

            break

    if not test_result["sku_found_in_results"]:
        print(f"\n✗ SKU {test_case.correct_sku} NOT found in top {len(results)} results")

    return test_result


def run_all_tests():
    """Run all test cases and summarize results."""
    pc, index, openai_client = init_clients()

    all_results = []

    print("\n" + "="*80)
    print("KUGELHAHN PP-H TESTS (PE Stumpfschweißen)")
    print("="*80)
    for tc in KUGELHAHN_PP_TEST_CASES:
        result = run_test_case(tc, index, openai_client, pc)
        all_results.append(result)

    print("\n" + "="*80)
    print("KUGELHAHN PVC-U TESTS (Klebemuffe)")
    print("="*80)
    for tc in KUGELHAHN_PVC_TEST_CASES:
        result = run_test_case(tc, index, openai_client, pc)
        all_results.append(result)

    print("\n" + "="*80)
    print("PE-HD BOGEN TESTS (GBE-SDR17)")
    print("="*80)
    for tc in PE_BOGEN_TEST_CASES:
        result = run_test_case(tc, index, openai_client, pc)
        all_results.append(result)

    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)

    passed = sum(1 for r in all_results if r["passed"])
    sku_found = sum(1 for r in all_results if r["sku_found_in_results"])

    print(f"Total tests: {len(all_results)}")
    print(f"SKU found in results: {sku_found}/{len(all_results)}")
    print(f"Full verification passed: {passed}/{len(all_results)}")

    print("\nDetailed results:")
    for r in all_results:
        status = "✓ PASS" if r["passed"] else "✗ FAIL"
        sku_status = f"(rank #{r['chunk_rank']})" if r["sku_found_in_results"] else "(NOT FOUND)"
        print(f"  {r['position']}: {status} - {r['product']} {sku_status}")

    return all_results


if __name__ == "__main__":
    run_all_tests()
