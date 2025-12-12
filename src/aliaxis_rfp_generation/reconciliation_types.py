"""Data models for PO and Invoice reconciliation."""

from datetime import datetime
from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class LineItem(BaseModel):
    """Represents a line item in a PO or Invoice."""

    sku: Optional[str] = Field(None, description="Product SKU/Item code")
    description: str = Field(description="Product/service description")
    quantity: float = Field(description="Quantity ordered/invoiced")
    unit: Optional[str] = Field(None, description="Unit of measure (pieces, kg, etc.)")
    unit_price: float = Field(description="Price per unit")
    total: float = Field(description="Line total (quantity * unit_price)")


class POData(BaseModel):
    """Purchase Order data structure."""

    po_number: str = Field(description="Purchase Order number")
    vendor: str = Field(description="Vendor/Supplier name")
    order_date: Optional[str] = Field(None, description="Order date")
    expected_delivery: Optional[str] = Field(None, description="Expected delivery date")
    payment_terms: Optional[str] = Field(None, description="Payment terms")

    # Financial data
    line_items: List[LineItem] = Field(default=[], description="Line items in the PO")
    subtotal: float = Field(description="Subtotal before tax")
    tax_amount: Optional[float] = Field(None, description="Tax amount")
    shipping: Optional[float] = Field(None, description="Shipping/freight charges")
    total: float = Field(description="Total amount")

    # Raw data from extraction
    raw_text: Optional[str] = Field(None, description="Raw extracted text")
    metadata: dict = Field(default={}, description="Additional metadata")


class InvoiceData(BaseModel):
    """Invoice data structure."""

    invoice_number: str = Field(description="Invoice number")
    invoice_date: str = Field(description="Invoice date")
    po_reference: Optional[str] = Field(None, description="Reference to PO number")
    vendor: str = Field(description="Vendor/Supplier name")
    due_date: Optional[str] = Field(None, description="Payment due date")

    # Financial data
    line_items: List[LineItem] = Field(default=[], description="Line items in the invoice")
    subtotal: float = Field(description="Subtotal before tax")
    tax_amount: Optional[float] = Field(None, description="Tax amount")
    shipping: Optional[float] = Field(None, description="Shipping/freight charges")
    total: float = Field(description="Total amount due")

    # Raw data from extraction
    raw_text: Optional[str] = Field(None, description="Raw extracted text")
    metadata: dict = Field(default={}, description="Additional metadata")


class Discrepancy(BaseModel):
    """Represents a discrepancy between PO and Invoice."""

    field: str = Field(description="Field name where discrepancy found")
    po_value: str = Field(description="Value in PO")
    invoice_value: str = Field(description="Value in Invoice")
    difference: str = Field(description="Calculated difference")
    percentage_diff: Optional[float] = Field(None, description="Percentage difference for amounts")
    severity: Literal["HIGH", "MEDIUM", "LOW", "INFO"] = Field(
        description="Severity level of the discrepancy"
    )
    within_tolerance: bool = Field(
        default=False, description="Whether difference is within configured tolerance"
    )


class RemediationSuggestion(BaseModel):
    """Suggested remediation action for discrepancies."""

    action: str = Field(description="Recommended action")
    reasoning: str = Field(description="Explanation for the recommendation")
    priority: Literal["HIGH", "MEDIUM", "LOW"] = Field(description="Priority level")
    steps: List[str] = Field(default=[], description="Steps to implement the action")
    alternative_actions: List[str] = Field(
        default=[], description="Alternative actions to consider"
    )


class ReconciliationState(BaseModel):
    """State for the reconciliation flow."""

    # Input documents
    po_path: str = Field(default="", description="Path to PO document")
    invoice_path: str = Field(default="", description="Path to Invoice document")

    # Extracted data
    po_data: Optional[POData] = None
    invoice_data: Optional[InvoiceData] = None

    # Unstructured processing results
    po_elements: List[dict] = Field(default=[], description="Elements from PO processing")
    invoice_elements: List[dict] = Field(default=[], description="Elements from Invoice processing")

    # Reconciliation results
    discrepancies: List[Discrepancy] = Field(default=[])
    remediation_suggestions: List[RemediationSuggestion] = Field(default=[])
    reconciliation_report: str = Field(default="", description="Final markdown report")
    reconciliation_status: Literal["PENDING", "IN_PROGRESS", "COMPLETE", "ERROR"] = Field(
        default="PENDING"
    )

    # Tolerance configuration (can be overridden)
    tolerance_percentage: float = Field(default=0.05, description="Percentage tolerance (0.05 = 5%)")
    tolerance_absolute: float = Field(default=100.0, description="Absolute dollar tolerance")
    tolerance_rule: Literal["whichever_is_lower", "whichever_is_higher"] = Field(
        default="whichever_is_lower"
    )

    # Metadata
    processed_at: Optional[datetime] = None
    processing_time: Optional[float] = None
