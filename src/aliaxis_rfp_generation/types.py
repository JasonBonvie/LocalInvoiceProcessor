from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field

# class ProductSpecs(BaseModel):
#     """Individual specification with metadata"""

#     name: str = Field(description="Specification name")
#     value: str = Field(description="Specification value")
#     criticality: Optional[str] = Field(
#         default=None, description="MANDATORY, PREFERRED, or FLEXIBLE"
#     )
#     unit: Optional[str] = Field(default=None, description="Unit of measurement")


class ProductDetails(BaseModel):
    """Product as described in RFP"""

    product_name: str = Field(description="Product name in original language")
    product_description: str = Field(description="Full description from RFP")
    # specifications: List[ProductSpecs] = Field(description="All specifications")
    # quantity: Optional[str] = Field(default=None, description="Quantity required")
    position_number: Optional[str] = Field(
        default=None, description="Position/item number in RFP"
    )


class AliaxisProductMatch(BaseModel):
    """Single catalogue product match"""

    sku: str = Field(description="Product SKU/Best.-Nr.")
    product_name: str = Field(description="Product name from catalogue")
    # specifications: List[ProductSpecs] = Field(
    #     description="Specifications from catalogue"
    # )
    match_score: Literal["EXCELLENT", "GOOD", "PARTIAL", "POOR", "NONE"] = Field(
        description=" Quality of the match between the RFP product and the catalogue product. EXCELLENT, GOOD, PARTIAL, POOR, or NONE"
    )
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


class RFPExtractionResult(BaseModel):
    """Complete extraction result"""

    products: List[MatchedProduct] = Field(description="All products processed")


class EvaluationScore(BaseModel):
    """Score for the evaluation"""

    score: float = Field(
        default=0.0, description="Confidence score 0-1", ge=0.0, le=1.0
    )
    reason: str = Field(description="Reason for the score")
    feedback: str = Field(description="Feedback for iterative improvement")
