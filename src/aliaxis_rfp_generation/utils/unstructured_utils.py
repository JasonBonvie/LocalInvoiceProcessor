import uuid
from typing import Any, Dict, List, Optional

from unstructured.chunking.title import chunk_by_title
from unstructured.documents.elements import Element, ElementMetadata
from unstructured.partition.pdf import partition_pdf


class ChunkMetadata:
    """
    Enhanced metadata for a chunk that combines native Unstructured metadata
    with custom fields for vector search and retrieval.
    """

    def __init__(
        self,
        chunk_id: str,
        document_id: str,
        chunk_index: int,
        native_metadata: ElementMetadata,
        page_numbers: Optional[List[int]] = None,
        section_hierarchy: Optional[List[str]] = None,
    ):
        # Custom fields
        self.chunk_id = chunk_id
        self.document_id = document_id
        self.chunk_index = chunk_index

        # Native Unstructured metadata
        self.native_metadata = native_metadata

        # Extracted fields (with fallbacks)
        self.page_numbers = page_numbers or []
        self.section_hierarchy = section_hierarchy or []

    def to_dict(self) -> Dict[str, Any]:
        """Convert metadata to dictionary format, combining custom and native fields."""
        # Start with native metadata
        metadata_dict = {}

        # Add native metadata fields if they exist
        if self.native_metadata:
            native_fields = [
                "filename",
                "file_directory",
                "filetype",
                "last_modified",
                "page_number",
                "languages",
                "parent_id",
                "category_depth",
                "is_continuation",
                "detection_class_prob",
            ]

            for field in native_fields:
                value = getattr(self.native_metadata, field, None)
                if value is not None:
                    metadata_dict[field] = value

            # Handle coordinates separately (convert to serializable format)
            if (
                hasattr(self.native_metadata, "coordinates")
                and self.native_metadata.coordinates
            ):
                metadata_dict["coordinates"] = {
                    "points": self.native_metadata.coordinates.points,
                    "system": getattr(self.native_metadata.coordinates, "system", None),
                }

        # Add custom fields
        metadata_dict.update(
            {
                "chunk_id": self.chunk_id,
                "document_id": self.document_id,
                "chunk_index": self.chunk_index,
                "page_numbers": self.page_numbers,
                "section_hierarchy": self.section_hierarchy,
            }
        )

        return metadata_dict


class Chunk:
    """A chunk with content and metadata."""

    def __init__(self, content: str, metadata: ChunkMetadata):
        self.content = content
        self.metadata = metadata

    def to_dict(self) -> Dict[str, Any]:
        """Convert chunk to dictionary format."""
        return {"content": self.content, "metadata": self.metadata.to_dict()}


def extract_elements(
    pdf_path: str,
    languages: List[str] = ["eng"],
    strategy: str = "auto",
    include_page_breaks: bool = True,
    infer_table_structure: bool = True,
    extract_images_in_pdf: bool = True,
    extract_image_block_types: Optional[List[str]] = ["Image", "Table"],
    extract_forms: bool = False,
) -> List[Element]:
    """
    Extracts elements from a PDF file using the unstructured library with enhanced metadata.

    Strategy options:
    - "auto": Automatically determines best strategy based on document
    - "fast": Quick extraction without OCR (text-based PDFs only)
    - "hi_res": Uses OCR and layout detection for better accuracy (needed for scanned PDFs)
    - "ocr_only": Forces OCR on all content

    Args:
        pdf_path: The path to the PDF file.
        languages: A list of language codes for the document.
        strategy: The extraction strategy to use (default: "auto").
        include_page_breaks: Include page break elements in output.
        infer_table_structure: Whether to infer table structures (only works with hi_res strategy).
        extract_images_in_pdf: Whether to extract images from the PDF (requires hi_res strategy).
        extract_image_block_types: Types of image blocks to extract (e.g., ["Image", "Table"]).
        extract_forms: Whether to extract form data.

    Returns:
        A list of Element objects from the PDF with rich metadata.
    """
    # Note: partition_pdf handles metadata internally - there's no 'include_metadata' parameter
    return partition_pdf(
        filename=pdf_path,
        strategy=strategy,
        languages=languages,
        include_page_breaks=include_page_breaks,
        infer_table_structure=infer_table_structure,
        extract_images_in_pdf=extract_images_in_pdf,
        extract_image_block_types=extract_image_block_types,
        extract_forms=extract_forms,
        extract_image_block_to_payload=True,
    )


def _extract_metadata_from_chunk(chunk_element: Element) -> tuple[List[int], List[str]]:
    """
    Extract page numbers and section hierarchy from a chunk using native metadata.

    Args:
        chunk_element: A chunked element (CompositeElement or Table)

    Returns:
        A tuple of (page_numbers, section_hierarchy)
    """
    page_numbers = set()
    section_hierarchy = []

    # First, check chunk's own metadata
    if hasattr(chunk_element, "metadata") and chunk_element.metadata:
        # Extract page number from chunk
        if (
            hasattr(chunk_element.metadata, "page_number")
            and chunk_element.metadata.page_number
        ):
            page_numbers.add(chunk_element.metadata.page_number)

        # Extract section info if available
        if (
            hasattr(chunk_element.metadata, "section")
            and chunk_element.metadata.section
        ):
            section_hierarchy.append(chunk_element.metadata.section)

    # Then check original elements if available
    if (
        hasattr(chunk_element.metadata, "orig_elements")
        and chunk_element.metadata.orig_elements
    ):
        for elem in chunk_element.metadata.orig_elements:
            # Page numbers
            if hasattr(elem.metadata, "page_number") and elem.metadata.page_number:
                page_numbers.add(elem.metadata.page_number)

            # Build section hierarchy from titles and headers
            if elem.category in ["Title", "Header"]:
                # Check for parent_id to maintain hierarchy
                if hasattr(elem.metadata, "parent_id") and elem.metadata.parent_id:
                    # This is a sub-section
                    section_hierarchy.append(elem.text)
                else:
                    # This is a top-level section
                    section_hierarchy = [elem.text]  # Reset hierarchy

            # Also check for explicit section metadata
            if hasattr(elem.metadata, "section") and elem.metadata.section:
                if elem.metadata.section not in section_hierarchy:
                    section_hierarchy.append(elem.metadata.section)

    return sorted(list(page_numbers)), section_hierarchy


def chunk_elements(
    elements: List[Element], document_id: str | None = None
) -> List[Chunk]:
    """
    Chunks a list of unstructured elements into text chunks with rich metadata.

    Implements the hybrid chunking strategy with:
    - By-title chunking (preserves semantic boundaries)
    - 10-20% overlap between chunks (600 chars out of 3000)
    - Section hierarchy tracking
    - Page number tracking
    - Element ID tracking for traceability

    Technical Specifications:
    - max_characters: 3000-4000 (optimal for GPT-4)
    - new_after_n_chars: 2500 (soft limit)
    - combine_text_under_n_chars: 1000 (merge small sections)
    - multipage_sections: True (allow sections to span pages)
    - overlap: 600 chars (~20% of max_characters)

    Args:
        elements: A list of Element objects to chunk.
        document_id: Optional document identifier. If not provided, generates a UUID.

    Returns:
        A list of Chunk objects with content and metadata.
    """
    # Generate document ID if not provided
    if document_id is None:
        document_id = str(uuid.uuid4())

    # Perform chunking with by_title strategy
    chunked_elements = chunk_by_title(
        elements,
        max_characters=3500,  # Hard max: 3000-4000 chars (optimal for GPT-4)
        new_after_n_chars=2500,  # Soft max: prefer 2500 chars
        combine_text_under_n_chars=500,  # Combine small sections under 500 chars
        overlap=600,  # 600 char overlap (~17-20% of max_characters)
        overlap_all=False,  # Only overlap on split chunks (preserves semantic boundaries)
        multipage_sections=True,  # Allow sections to span pages
        include_orig_elements=True,  # Include original elements for metadata extraction
    )

    chunks = []

    for idx, chunk_element in enumerate(chunked_elements):
        # Generate unique chunk ID
        chunk_id = str(uuid.uuid4())

        # Extract metadata using native fields
        page_numbers, section_hierarchy = _extract_metadata_from_chunk(chunk_element)

        # Create metadata object with native metadata preserved
        metadata = ChunkMetadata(
            chunk_id=chunk_id,
            document_id=document_id,
            chunk_index=idx,
            native_metadata=chunk_element.metadata,
            page_numbers=page_numbers,
            section_hierarchy=section_hierarchy,
        )

        # Create chunk object
        chunk = Chunk(content=chunk_element.text, metadata=metadata)
        chunks.append(chunk)

    return chunks
