import uuid
from typing import Any, Dict, List

from unstructured.chunking.title import chunk_by_title
from unstructured.documents.elements import Element
from unstructured.partition.pdf import partition_pdf


class ChunkMetadata:
    """Metadata for a chunk following the hybrid chunking strategy."""

    def __init__(
        self,
        chunk_id: str,
        document_id: str,
        page_numbers: List[int],
        section_hierarchy: List[str],
        chunk_index: int,
        element_ids: List[str],
    ):
        self.chunk_id = chunk_id
        self.document_id = document_id
        self.page_numbers = page_numbers
        self.section_hierarchy = section_hierarchy
        self.chunk_index = chunk_index
        self.element_ids = element_ids

    def to_dict(self) -> Dict[str, Any]:
        """Convert metadata to dictionary format."""
        return {
            "chunk_id": self.chunk_id,
            "document_id": self.document_id,
            "page_numbers": self.page_numbers,
            "section_hierarchy": self.section_hierarchy,
            "chunk_index": self.chunk_index,
            "element_ids": self.element_ids,
        }


class Chunk:
    """A chunk with content and metadata."""

    def __init__(self, content: str, metadata: ChunkMetadata):
        self.content = content
        self.metadata = metadata

    def to_dict(self) -> Dict[str, Any]:
        """Convert chunk to dictionary format."""
        return {"content": self.content, "metadata": self.metadata.to_dict()}


def extract_elements(
    pdf_path: str, languages: List[str] = ["eng"], strategy: str = "auto"
) -> List[Element]:
    """
    Extracts elements from a PDF file using the unstructured library.

    Strategy options:
    - "auto": Automatically determines best strategy based on document
    - "fast": Quick extraction without OCR (text-based PDFs only)
    - "hi_res": Uses OCR for better accuracy (needed for scanned PDFs)
    - "ocr_only": Forces OCR on all content

    Args:
        pdf_path: The path to the PDF file.
        languages: A list of language codes for the document.
        strategy: The extraction strategy to use (default: "auto").

    Returns:
        A list of Element objects from the PDF.
    """
    return partition_pdf(filename=pdf_path, strategy=strategy, languages=languages)


def _extract_section_hierarchy(chunk_element: Element) -> List[str]:
    """
    Extract section hierarchy from a chunk by analyzing its original elements.

    Args:
        chunk_element: A chunked element (CompositeElement or Table)

    Returns:
        A list of section titles in hierarchical order
    """
    hierarchy = []

    # Access original elements that were combined to form this chunk
    if hasattr(chunk_element.metadata, "orig_elements"):
        orig_elements = chunk_element.metadata.orig_elements
        if orig_elements:
            # Extract Title elements to build hierarchy
            for elem in orig_elements:
                if elem.category == "Title":
                    hierarchy.append(elem.text)

    return hierarchy


def _extract_page_numbers(chunk_element: Element) -> List[int]:
    """
    Extract unique page numbers from a chunk's original elements.

    Args:
        chunk_element: A chunked element (CompositeElement or Table)

    Returns:
        A sorted list of unique page numbers
    """
    page_numbers = set()

    # Access original elements
    if hasattr(chunk_element.metadata, "orig_elements"):
        orig_elements = chunk_element.metadata.orig_elements
        if orig_elements:
            for elem in orig_elements:
                if hasattr(elem.metadata, "page_number") and elem.metadata.page_number:
                    page_numbers.add(elem.metadata.page_number)

    # Fallback to chunk's own page_number if no orig_elements
    if not page_numbers and hasattr(chunk_element.metadata, "page_number"):
        if chunk_element.metadata.page_number:
            page_numbers.add(chunk_element.metadata.page_number)

    return sorted(list(page_numbers))


def _extract_element_ids(chunk_element: Element) -> List[str]:
    """
    Extract element IDs from a chunk's original elements.

    Args:
        chunk_element: A chunked element (CompositeElement or Table)

    Returns:
        A list of element IDs
    """
    element_ids = []

    # Access original elements
    if hasattr(chunk_element.metadata, "orig_elements"):
        orig_elements = chunk_element.metadata.orig_elements
        if orig_elements:
            for elem in orig_elements:
                if hasattr(elem, "id") and elem.id:
                    element_ids.append(elem.id)

    # Fallback to chunk's own ID if no orig_elements
    if not element_ids and hasattr(chunk_element, "id"):
        if chunk_element.id:
            element_ids.append(chunk_element.id)

    return element_ids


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

        # Extract metadata from the chunk
        page_numbers = _extract_page_numbers(chunk_element)
        section_hierarchy = _extract_section_hierarchy(chunk_element)
        element_ids = _extract_element_ids(chunk_element)

        # Create metadata object
        metadata = ChunkMetadata(
            chunk_id=chunk_id,
            document_id=document_id,
            page_numbers=page_numbers,
            section_hierarchy=section_hierarchy,
            chunk_index=idx,
            element_ids=element_ids,
        )

        # Create chunk object
        chunk = Chunk(content=chunk_element.text, metadata=metadata)
        chunks.append(chunk)

    return chunks


def chunk_text(pdf_path: str, languages: List[str] = ["eng"]) -> List[str]:
    """
    Chunks the given PDF using unstructured.
    This is kept for backward compatibility - returns only text content.

    Args:
        pdf_path: The path to the PDF file.
        languages: A list of language codes for the document.

    Returns:
        A list of text chunks (without metadata).
    """
    elements = extract_elements(pdf_path, languages)
    chunks = chunk_elements(elements)
    return [chunk.content for chunk in chunks]
