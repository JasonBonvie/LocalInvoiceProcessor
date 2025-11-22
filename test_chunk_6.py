#!/usr/bin/env python
"""
Standalone test script for testing extraction with only chunk 6.
This script can be run directly without using the full flow.
"""

import json
import os
from pathlib import Path

from crewai import LLM, Agent
from crewai_tools import QdrantVectorSearchTool
from crewai_tools.tools.qdrant_vector_search_tool.qdrant_search_tool import QdrantConfig
from dotenv import load_dotenv

from aliaxis_rfp_generation.llm_eval import evaluate_agent_output
from aliaxis_rfp_generation.prompt_templates import (
    EXTRACTION_TASK_PROMPT,
    PLAN_GENERATION_PROMPT,
)
from aliaxis_rfp_generation.types import RFPExtractionResult
from aliaxis_rfp_generation.utils.unstructured_chunking import ChunkPdf

# Load environment variables
load_dotenv()


def test_single_chunk():
    """Test extraction with only chunk 6"""

    print("=" * 80)
    print("SINGLE CHUNK TEST - CHUNK 6")
    print("=" * 80)

    # S3 URI for the PDF
    rfp_path_s3_uri = "s3://crewai-fde/nicola/customer_aliaxis_rfp_automation/Germany/Willich, Industriestraße und Stichwege/LV-Baustoffe.pdf"

    # Initialize the chunk processor
    print("\n1. Initializing chunk processor...")
    chunk_processor = ChunkPdf()

    # Check if chunks already exist
    chunk_dir = Path("tmp/chunks")
    if chunk_dir.exists() and any(chunk_dir.glob("*.json")):
        print("   Loading existing chunks from disk...")
        chunks = []
        for chunk_file in sorted(chunk_dir.glob("*.json")):
            with open(chunk_file, "r", encoding="utf-8") as f:
                chunks.append(json.load(f))
        print(f"   Loaded {len(chunks)} chunks from {chunk_dir}")
    else:
        print("   Processing PDF to generate chunks...")
        chunks = chunk_processor.chunk_pdf(rfp_path_s3_uri)
        print(f"   Generated {len(chunks)} chunks")

    # Select chunk 6 (or last chunk if fewer than 7 chunks)
    if len(chunks) <= 6:
        chunk_index = len(chunks) - 1
        print(f"\n2. Warning: Only {len(chunks)} chunks available. Using chunk {chunk_index} (last chunk)")
    else:
        chunk_index = 6
        print(f"\n2. Using chunk {chunk_index}")

    chunk_data = chunks[chunk_index]

    # Display chunk info
    print(f"\n3. Chunk Information:")
    print(f"   - Document: {chunk_data.get('document_name', 'Unknown')}")
    print(f"   - Chunk Index: {chunk_data.get('chunk_index', chunk_index)}")
    if 'chunk_metadata' in chunk_data:
        metadata = chunk_data['chunk_metadata']
        print(f"   - Page Number: {metadata.get('page_number', 'N/A')}")
        print(f"   - Languages: {metadata.get('languages', ['unknown'])}")
    print(f"   - Text Length: {len(chunk_data.get('chunk_text', ''))}")
    print(f"   - Preview: {chunk_data.get('chunk_text', '')[:200]}...")

    # Initialize LLMs
    print("\n4. Initializing LLMs...")
    llm_planning = LLM(
        model="anthropic/claude-haiku-4-5",
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        temperature=0.3,
        max_tokens=50000,
    )
    llm_extraction = LLM(
        model="anthropic/claude-sonnet-4-5",
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        temperature=0.3,
        max_tokens=50000,
    )
    print("   LLMs initialized")

    # Generate extraction plan
    language = "German"
    print(f"\n5. Generating extraction plan in {language}...")
    plan = llm_planning.call(
        PLAN_GENERATION_PROMPT.format(
            language=language,
            chunk_data=json.dumps(chunk_data, ensure_ascii=False, indent=2)
        )
    )

    # Save plan
    os.makedirs("tmp", exist_ok=True)
    plan_path = "tmp/extraction_plan_chunk_6.md"
    with open(plan_path, "w", encoding="utf-8") as f:
        f.write(plan)
    print(f"   Plan saved to {plan_path}")
    print(f"   Plan preview: {plan[:300]}...")

    # Initialize Qdrant tool
    print("\n6. Initializing Qdrant search tool...")
    qdrant_tool = QdrantVectorSearchTool(
        qdrant_config=QdrantConfig(
            qdrant_url=os.getenv("QDRANT_URL"),
            qdrant_api_key=os.getenv("QDRANT_KEY"),
            collection_name=os.getenv("QDRANT_COLLECTION_NAME"),
        ),
    )
    print("   Qdrant tool initialized")

    # Create extraction agent
    print("\n7. Creating extraction agent with guardrail...")
    agent = Agent(
        role="Product Requirements Analyst",
        goal="Identify and match RFP product requirements with catalogue items",
        backstory="Expert in analyzing technical specifications and matching products based on compliance requirements.",
        verbose=True,
        tools=[qdrant_tool],
        guardrail=evaluate_agent_output(
            chunk_text=json.dumps(chunk_data, ensure_ascii=False),
            extraction_plan=plan,
            threshold=0.7,
        ),
        guardrail_max_retries=4,
        llm=llm_extraction,
    )
    print("   Agent created")

    # Format the extraction task
    task = EXTRACTION_TASK_PROMPT.format(
        plan=plan,
        chunk_data=json.dumps(chunk_data, ensure_ascii=False, indent=2)
    )

    # Execute extraction
    print("\n8. Executing extraction...")
    print("   This may take a few minutes...")
    result = agent.kickoff(task, response_format=RFPExtractionResult)

    # Display and save results
    print("\n" + "=" * 80)
    print("EXTRACTION RESULTS:")
    print("=" * 80)

    if hasattr(result, 'pydantic'):
        result_dict = result.pydantic.model_dump()
        print(json.dumps(result_dict, ensure_ascii=False, indent=2))

        # Save result
        result_path = "tmp/extraction_result_chunk_6.json"
        with open(result_path, "w", encoding="utf-8") as f:
            json.dump(result_dict, f, ensure_ascii=False, indent=2)
        print(f"\n9. Result saved to {result_path}")

        # Display summary
        print("\n10. Summary:")
        print(f"    - Number of extractions: {len(result_dict.get('extractions', []))}")
        if 'extractions' in result_dict and result_dict['extractions']:
            for i, extraction in enumerate(result_dict['extractions'], 1):
                print(f"\n    Extraction {i}:")
                print(f"      Item: {extraction.get('item_identifier', 'N/A')}")
                print(f"      Description: {extraction.get('item_description', 'N/A')[:100]}...")
                print(f"      Match Status: {extraction.get('match_status', 'N/A')}")
                print(f"      Confidence: {extraction.get('confidence_score', 'N/A')}")
                if extraction.get('matched_product'):
                    print(f"      Matched Product: {extraction['matched_product']}")
    else:
        print("Raw result:")
        print(result)

    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)

    return result


if __name__ == "__main__":
    test_single_chunk()