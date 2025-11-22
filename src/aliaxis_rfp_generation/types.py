from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class ProductSpecs(BaseModel):
    """Individual specification with metadata"""

    name: str = Field(description="Specification name")
    value: str = Field(description="Specification value")
    criticality: Optional[str] = Field(
        default=None, description="MANDATORY, PREFERRED, or FLEXIBLE"
    )
    unit: Optional[str] = Field(default=None, description="Unit of measurement")


class ProductDetails(BaseModel):
    """Product as described in RFP"""

    product_name: str = Field(description="Product name in original language")
    product_description: str = Field(description="Full description from RFP")
    specifications: List[ProductSpecs] = Field(description="All specifications")
    quantity: Optional[str] = Field(default=None, description="Quantity required")
    position_number: Optional[str] = Field(
        default=None, description="Position/item number in RFP"
    )


class SearchEffort(BaseModel):
    """Track search attempts for transparency"""

    query: str = Field(description="Search query used")
    result_count: int = Field(description="Number of results returned")
    found_relevant: bool = Field(description="Whether relevant results found")
    timestamp: Optional[datetime] = Field(default_factory=datetime.now)


class AliaxisProductMatch(BaseModel):
    """Single catalogue product match"""

    sku: str = Field(description="Product SKU/Best.-Nr.")
    product_name: str = Field(description="Product name from catalogue")
    specifications: List[ProductSpecs] = Field(
        description="Specifications from catalogue"
    )
    match_score: str = Field(description="EXCELLENT, GOOD, PARTIAL, POOR, or NONE")
    dimension_match: Optional[str] = Field(
        default=None,
        description="How dimensions were matched (e.g., 'd=280 exact match')",
    )
    source_page: Optional[int] = Field(default=None, description="Catalogue page")
    confidence: float = Field(
        default=0.0, description="Confidence score 0-1", ge=0.0, le=1.0
    )


class MatchedProduct(BaseModel):
    """Complete matched product with search history"""

    rfp_product: ProductDetails = Field(description="Product from RFP")
    catalogue_matches: List[AliaxisProductMatch] = Field(
        description="Matched products from catalogue (best first)"
    )
    search_efforts: List[SearchEffort] = Field(
        default_factory=list, description="Search attempts made"
    )
    match_status: str = Field(
        description="FOUND, PARTIAL, NOT_FOUND, or CATALOGUE_MISMATCH"
    )
    notes: Optional[str] = Field(
        default=None, description="Additional notes or gaps identified"
    )


class RFPExtractionResult(BaseModel):
    """Complete extraction result"""

    products: List[MatchedProduct] = Field(description="All products processed")
    document_metadata: dict = Field(
        default_factory=dict, description="Source document information"
    )
    extraction_timestamp: datetime = Field(
        default_factory=datetime.now, description="When extraction was performed"
    )
    total_searches: int = Field(
        default=0, description="Total number of searches performed"
    )


class EvaluationScore(BaseModel):
    """Score for the evaluation"""

    score: float = Field(
        default=0.0, description="Confidence score 0-1", ge=0.0, le=1.0
    )
    reason: str = Field(description="Reason for the score")
    feedback: str = Field(description="Feedback for iterative improvement")
