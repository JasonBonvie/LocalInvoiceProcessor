"""Document processing utilities for PO and Invoice extraction using Unstructured API."""

import os
from pathlib import Path
from typing import List, Dict, Any, Optional, Literal
import json

from unstructured_client import UnstructuredClient
from unstructured_client.models import operations, shared


def process_document(
    document_path: str,
    document_type: Optional[Literal["po", "invoice", "auto"]] = "auto",
    strategy: str = "hi_res",
    languages: List[str] = ["eng"],
) -> Dict[str, Any]:
    """
    Process a document (PO or Invoice) using Unstructured API.

    Args:
        document_path: Path to the document file
        document_type: Type of document (po, invoice, or auto-detect)
        strategy: Unstructured processing strategy
        languages: List of language codes for OCR

    Returns:
        Dictionary containing:
        - elements: List of extracted elements
        - tables: Extracted tables
        - metadata: Document metadata
        - document_type: Detected or specified document type
    """
    document_path = Path(document_path)
    if not document_path.exists():
        raise FileNotFoundError(f"Document not found: {document_path}")

    client = UnstructuredClient(api_key_auth=os.getenv("UNSTRUCTURED_API_KEY"))

    # Read file content
    with open(document_path, "rb") as f:
        file_content = f.read()

    # Determine file type from extension
    file_extension = document_path.suffix.lower()

    # Create files object based on file type
    files = shared.Files(
        content=file_content,
        file_name=document_path.name
    )

    # Create partition request with table structure inference
    req = operations.PartitionRequest(
        partition_parameters=shared.PartitionParameters(
            files=files,
            strategy=shared.Strategy(strategy),
            languages=languages,
            pdf_infer_table_structure=True if file_extension == ".pdf" else False,
            include_page_breaks=True,
            # Don't chunk - we want all elements
            chunking_strategy=None,
        )
    )

    print(f"Processing {document_path.name} with Unstructured API...")
    res = client.general.partition(request=req)

    # Process elements and extract structured data
    elements = []
    tables = []
    text_content = []

    for element in res.elements:
        element_dict = {
            "type": element.get("type", ""),
            "text": element.get("text", ""),
            "metadata": element.get("metadata", {})
        }
        elements.append(element_dict)

        # Collect tables separately
        if element.get("type") == "Table":
            table_data = {
                "text": element.get("text", ""),
                "html": element.get("metadata", {}).get("text_as_html", ""),
                "page": element.get("metadata", {}).get("page_number")
            }
            tables.append(table_data)

        # Collect text for document type detection
        text_content.append(element.get("text", ""))

    # Auto-detect document type if needed
    if document_type == "auto":
        full_text = " ".join(text_content).lower()
        if "purchase order" in full_text or "p.o." in full_text or "po number" in full_text:
            document_type = "po"
        elif "invoice" in full_text or "bill" in full_text or "invoice number" in full_text:
            document_type = "invoice"
        else:
            # Default based on common patterns
            document_type = "invoice" if "total due" in full_text else "po"

    return {
        "elements": elements,
        "tables": tables,
        "document_type": document_type,
        "metadata": {
            "file_name": document_path.name,
            "file_path": str(document_path),
            "total_elements": len(elements),
            "total_tables": len(tables),
            "pages": _extract_page_count(elements)
        },
        "raw_text": "\n".join(text_content)
    }


def extract_financial_data(elements: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Extract financial data (line items, totals) from document elements.

    Args:
        elements: List of document elements from Unstructured

    Returns:
        Dictionary with extracted financial data
    """
    financial_data = {
        "line_items": [],
        "subtotal": None,
        "tax": None,
        "shipping": None,
        "total": None,
        "currency": "USD"  # Default currency
    }

    # Look for tables that might contain line items
    for element in elements:
        if element.get("type") == "Table":
            # Parse table for line items
            # This is simplified - real implementation would parse HTML tables
            table_text = element.get("text", "")
            # Extract line items from table text
            # (Implementation would depend on table structure)

    # Look for totals in text elements
    for element in elements:
        text = element.get("text", "").lower()

        # Extract subtotal
        if "subtotal" in text:
            amount = _extract_amount(text)
            if amount:
                financial_data["subtotal"] = amount

        # Extract tax
        if "tax" in text and "subtotal" not in text:
            amount = _extract_amount(text)
            if amount:
                financial_data["tax"] = amount

        # Extract shipping
        if "shipping" in text or "freight" in text:
            amount = _extract_amount(text)
            if amount:
                financial_data["shipping"] = amount

        # Extract total
        if "total" in text and "subtotal" not in text:
            amount = _extract_amount(text)
            if amount and (not financial_data["total"] or amount > financial_data["total"]):
                financial_data["total"] = amount

    return financial_data


def extract_document_metadata(
    elements: List[Dict[str, Any]],
    document_type: str
) -> Dict[str, Any]:
    """
    Extract metadata specific to document type (PO or Invoice).

    Args:
        elements: List of document elements
        document_type: Type of document ("po" or "invoice")

    Returns:
        Dictionary with document-specific metadata
    """
    metadata = {}
    full_text = " ".join([e.get("text", "") for e in elements])

    if document_type == "po":
        # Extract PO-specific fields
        metadata["po_number"] = _extract_pattern(full_text, r"P[.\s]?O[.\s]?#?\s*[:.-]?\s*(\S+)")
        metadata["vendor"] = _extract_vendor(elements)
        metadata["order_date"] = _extract_date(full_text, "order date")
        metadata["delivery_date"] = _extract_date(full_text, "delivery")
        metadata["payment_terms"] = _extract_pattern(full_text, r"payment terms[:\s]+([^,\n]+)")

    elif document_type == "invoice":
        # Extract Invoice-specific fields
        metadata["invoice_number"] = _extract_pattern(full_text, r"invoice\s*#?\s*[:.-]?\s*(\S+)", case_insensitive=True)
        metadata["invoice_date"] = _extract_date(full_text, "invoice date")
        metadata["due_date"] = _extract_date(full_text, "due date")
        metadata["po_reference"] = _extract_pattern(full_text, r"P[.\s]?O[.\s]?#?\s*[:.-]?\s*(\S+)")
        metadata["vendor"] = _extract_vendor(elements)

    return metadata


def _extract_page_count(elements: List[Dict[str, Any]]) -> int:
    """Extract the maximum page number from elements."""
    max_page = 0
    for element in elements:
        page = element.get("metadata", {}).get("page_number", 0)
        if page > max_page:
            max_page = page
    return max_page


def _extract_amount(text: str) -> Optional[float]:
    """Extract monetary amount from text."""
    import re
    # Look for patterns like $1,234.56 or 1234.56
    pattern = r"\$?\s*([\d,]+\.?\d*)"
    match = re.search(pattern, text)
    if match:
        # Remove commas and dollar signs
        amount_str = match.group(1).replace(",", "")
        try:
            return float(amount_str)
        except ValueError:
            return None
    return None


def _extract_pattern(
    text: str,
    pattern: str,
    case_insensitive: bool = False
) -> Optional[str]:
    """Extract first match of a regex pattern from text."""
    import re
    flags = re.IGNORECASE if case_insensitive else 0
    match = re.search(pattern, text, flags)
    if match and len(match.groups()) > 0:
        return match.group(1).strip()
    return None


def _extract_date(text: str, date_type: str) -> Optional[str]:
    """Extract date associated with a specific label."""
    import re
    # Look for patterns like "Invoice Date: 12/31/2024" or "Date: 2024-12-31"
    pattern = rf"{date_type}[:\s]+(\d{{1,2}}[/-]\d{{1,2}}[/-]\d{{2,4}}|\d{{4}}[/-]\d{{1,2}}[/-]\d{{1,2}})"
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        return match.group(1)
    return None


def _extract_vendor(elements: List[Dict[str, Any]]) -> Optional[str]:
    """Extract vendor/supplier name from document elements."""
    # Look for vendor in first few elements (usually in header)
    for i, element in enumerate(elements[:10]):
        text = element.get("text", "").lower()
        if "vendor" in text or "supplier" in text or "from:" in text:
            # Get the next element which might contain the vendor name
            if i + 1 < len(elements):
                return elements[i + 1].get("text", "").strip()
    return None


def save_processing_results(
    results: Dict[str, Any],
    output_path: Optional[str] = None
) -> str:
    """
    Save processing results to a JSON file.

    Args:
        results: Processing results dictionary
        output_path: Optional output path (defaults to tmp/)

    Returns:
        Path to saved file
    """
    if not output_path:
        output_dir = Path("tmp/processing_results")
        output_dir.mkdir(parents=True, exist_ok=True)
        doc_name = Path(results["metadata"]["file_name"]).stem
        output_path = output_dir / f"{doc_name}_processed.json"
    else:
        # Ensure parent directory exists even when output_path is provided
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False, default=str)

    print(f"Saved processing results to: {output_path}")
    return str(output_path)
