"""
Simplified Unstructured API integration using direct partition with chunking.

This module provides a single-call approach to PDF partitioning and chunking,
replacing the complex workflow-based approach.

Chunking produces:
- CompositeElement: Multiple text elements combined into one chunk
- Table: Isolated table element (never combined with others)
- TableChunk: Oversized table split into multiple chunks

Each chunk contains `orig_elements` in metadata - the original elements
that were combined, stored as Base64 + gzip compressed JSON.
"""

import base64
import json
import os
import zlib
from pathlib import Path
from typing import Any

from unstructured_client import UnstructuredClient
from unstructured_client.models import operations, shared


def extract_orig_elements(orig_elements: str) -> list[dict]:
    """
    Extract and decompress original elements from chunk metadata.

    Chunks consolidate multiple document elements. The original elements
    are preserved in compressed format and can be recovered using this function.

    Args:
        orig_elements: Base64 + gzip compressed JSON string

    Returns:
        List of original element dictionaries with full metadata
    """
    decoded = base64.b64decode(orig_elements)
    decompressed = zlib.decompress(decoded)
    return json.loads(decompressed.decode("utf-8"))


def process_pdf_to_chunks(
    pdf_path: str,
    output_dir: str = "tmp/chunks",
    max_characters: int = 1500,
    new_after_n_chars: int = 1000,
    combine_text_under_n_chars: int = 300,
    overlap: int = 350,
    multipage_sections: bool = False,
) -> list[dict[str, Any]]:
    """
    Process PDF using direct partition API with built-in chunking.

    Uses the 'by_title' chunking strategy which:
    - Respects section boundaries (Title elements start new chunks)
    - Optionally respects page boundaries
    - Combines small sections to fill chunks optimally
    - Isolates tables (never combined with text)

    Args:
        pdf_path: Path to local PDF file
        output_dir: Directory to save chunk JSON files
        max_characters: Hard maximum chunk size (no chunk exceeds this)
        new_after_n_chars: Soft limit - prefer to start new chunk after this
        combine_text_under_n_chars: Combine small sections under this size
        overlap: Character overlap between text-split chunks
        multipage_sections: Allow chunks to span multiple pages

    Returns:
        List of chunk dictionaries
    """
    pdf_path = Path(pdf_path)
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    doc_name = pdf_path.stem

    client = UnstructuredClient(api_key_auth=os.getenv("UNSTRUCTURED_API_KEY"))

    with open(pdf_path, "rb") as f:
        files = shared.Files(content=f.read(), file_name=pdf_path.name)

    req = operations.PartitionRequest(
        partition_parameters=shared.PartitionParameters(
            files=files,
            strategy=shared.Strategy.HI_RES,
            languages=["deu"],
            pdf_infer_table_structure=True,
            include_page_breaks=True,
            # Chunking parameters
            chunking_strategy="by_title",
            multipage_sections=multipage_sections,
            combine_text_under_n_chars=combine_text_under_n_chars,
            new_after_n_chars=new_after_n_chars,
            max_characters=max_characters,
            overlap=overlap,
            overlap_all=True,
        )
    )

    print(f"Processing {pdf_path.name} with Unstructured API...")
    res = client.general.partition(request=req)

    chunks = []
    for idx, element in enumerate(res.elements):
        metadata = element.get("metadata", {})

        # Build minimal chunk data structure (flat)
        chunk_data = {
            "chunk_index": idx,
            "text": element.get("text", ""),
            "text_as_html": metadata.get("text_as_html"),
            "page_numbers": [metadata.get("page_number")]
            if metadata.get("page_number")
            else [],
        }

        # Extract all page numbers from original elements
        if "orig_elements" in metadata:
            try:
                orig_elements = extract_orig_elements(metadata["orig_elements"])
                page_numbers = sorted(
                    set(
                        e.get("metadata", {}).get("page_number")
                        for e in orig_elements
                        if e.get("metadata", {}).get("page_number") is not None
                    )
                )
                if page_numbers:
                    chunk_data["page_numbers"] = page_numbers
            except Exception as e:
                print(f"Warning: Could not extract page numbers for chunk {idx}: {e}")

        # Save individual chunk file
        chunk_file = output_path / f"{doc_name}_chunk_{idx}.json"
        with open(chunk_file, "w", encoding="utf-8") as f:
            json.dump(chunk_data, f, ensure_ascii=False, indent=2)

        chunks.append(chunk_data)

    print(f"Processed {len(chunks)} chunks from {pdf_path.name}")
    return chunks
