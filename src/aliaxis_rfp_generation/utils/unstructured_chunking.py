import json
import os
from typing import Any, Dict, List

import markdownify
from unstructured.chunking.title import chunk_by_title
from unstructured.partition.pdf import partition_pdf

from aliaxis_rfp_generation.utils.detect_language import LanguageDetector
from aliaxis_rfp_generation.utils.s3 import download_s3_file


def convert_html_table_to_markdown(text_as_html: str) -> str:
    """
    Convert HTML table to clean markdown format for LLM consumption.

    Args:
        text_as_html: HTML table string

    Returns:
        Markdown formatted table or None if no table present
    """
    if not text_as_html or "<table>" not in text_as_html.lower():
        return None

    markdown = markdownify.markdownify(
        text_as_html,
        heading_style="ATX",
        strip=[],  # Don't strip any tags
    )
    return markdown.strip()


def extract_chunk_metadata(chunk) -> Dict[str, Any]:
    """
    Extract essential metadata from chunk, excluding heavy data like base64 images.

    This function preserves only the necessary metadata for LLM consumption:
    - Chunk text content
    - Essential file metadata (filename, page number, language, etc.)
    - HTML tables converted to markdown for better LLM readability

    Base64 images and detailed coordinates are excluded to minimize storage.

    Args:
        chunk: An unstructured chunk element

    Returns:
        Dictionary containing streamlined metadata in JSON-serializable format
    """
    metadata = {
        "chunk_text": chunk.text,
        "chunk_metadata": {},
    }

    # Extract only essential chunk-level metadata
    if hasattr(chunk, "metadata") and chunk.metadata:
        # Define fields we want to keep
        essential_fields = [
            "file_directory",
            "filename",
            "filetype",
            "languages",
            "last_modified",
            "page_number",
            "text_as_html",
        ]

        for field in essential_fields:
            if hasattr(chunk.metadata, field):
                value = getattr(chunk.metadata, field)
                if value is not None:
                    metadata["chunk_metadata"][field] = value

        # Convert HTML tables to markdown if present
        if hasattr(chunk.metadata, "text_as_html") and chunk.metadata.text_as_html:
            markdown_table = convert_html_table_to_markdown(chunk.metadata.text_as_html)
            if markdown_table:
                metadata["chunk_metadata"]["text_as_markdown"] = markdown_table

    return metadata


class ChunkPdf:
    """
    PDF chunking class for high-resolution parsing with table detection.

    This class uses unstructured's advanced PDF partitioning to:
    - Parse PDFs with high-resolution OCR strategy
    - Detect and extract tables as structured HTML/markdown
    - Preserve essential metadata without heavy payloads
    - Chunk content semantically while maintaining context
    """

    def __init__(self):
        self.language_detector = LanguageDetector()
        self.output_dir = "tmp/chunks"

    def chunk_pdf(self, rfp_path_s3_uri: str) -> List[Dict[str, Any]]:
        """
        Chunk the PDF into chunks with full metadata preservation.

        Args:
            rfp_path_s3_uri: S3 URI of the PDF file

        Returns:
            List of dictionaries containing chunk content and metadata
        """
        document_name = rfp_path_s3_uri.split("/")[-1].split(".")[0]
        pdf_path = download_s3_file(rfp_path_s3_uri, local_dir="tmp")
        detected_lang = self._detect_language(pdf_path)

        # Partition PDF with high-resolution strategy
        elements = partition_pdf(
            filename=pdf_path,
            strategy="hi_res",
            hi_res_model_name="yolox",
            languages=detected_lang,
            include_page_breaks=True,
            infer_table_structure=True,
            extract_images_in_pdf=True,
            extract_image_block_types=["Image", "Table"],
            extract_image_block_to_payload=True,
        )

        # Chunk elements with semantic boundaries preserved
        chunks = chunk_by_title(
            elements,
            max_characters=4500,
            new_after_n_chars=3500,
            combine_text_under_n_chars=1000,
            overlap=800,
            overlap_all=False,
            multipage_sections=True,
            include_orig_elements=True,  # Critical: preserves all original metadata
        )

        # Save chunks with full metadata
        os.makedirs(self.output_dir, exist_ok=True)

        processed_chunks = []
        for idx, chunk in enumerate(chunks):
            # Extract all metadata automatically
            chunk_data = extract_chunk_metadata(chunk)
            chunk_data["chunk_index"] = idx
            chunk_data["document_name"] = document_name
            processed_chunks.append(chunk_data)

        # Save chunks to disk
        for chunk_data in processed_chunks:
            chunk_filename = f"{document_name}_chunk_{chunk_data['chunk_index']}.json"
            chunk_path = os.path.join(self.output_dir, chunk_filename)

            with open(chunk_path, "w", encoding="utf-8") as f:
                json.dump(chunk_data, f, indent=2, ensure_ascii=False)

        return processed_chunks

    def _detect_language(self, pdf_path: str) -> List[str]:
        """
        Detect the language of the PDF.

        Args:
            pdf_path: Path to the PDF file

        Returns:
            List of detected language codes
        """
        detected_lang = self.language_detector.detect_language_from_pdf(pdf_path)
        # Ensure it's a list for unstructured
        if isinstance(detected_lang, str):
            return [detected_lang]
        return detected_lang
