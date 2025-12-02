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
    position_number: Optional[str] = Field(
        default=None, description="Position/item number in RFP"
    )
    # Quantity fields
    quantity: Optional[int] = Field(
        default=None, description="Numeric quantity required (e.g., 2000)"
    )
    quantity_unit: Optional[str] = Field(
        default=None, description="Unit of quantity: St (Stück), m (meter), kg, etc."
    )
    # Domain-aware extraction fields
    product_category: Optional[str] = Field(
        default=None, description="VALVE, FITTING, PIPE, or FLANGE"
    )
    material: Optional[str] = Field(
        default=None, description="Material code: PVC-U, PE-HD, PP-H, etc."
    )
    connection_type: Optional[str] = Field(
        default=None, description="Klebemuffe, Klebestutzen, Gewindemuffe, Flansch, etc."
    )
    d_dimension: Optional[int] = Field(
        default=None, description="Outer diameter (d/da) in mm - primary search dimension"
    )
    dn_dimension: Optional[int] = Field(
        default=None, description="Nominal diameter (DN) - verification dimension for valves"
    )
    wie_vor_reference: Optional[str] = Field(
        default=None, description="Position number of reference product for 'wie vor'"
    )


class AliaxisProductMatch(BaseModel):
    """Single catalogue product match"""

    sku: str = Field(description="Product SKU/Best.-Nr.")
    product_name: str = Field(description="Product name from catalogue")
    # specifications: List[ProductSpecs] = Field(
    #     description="Specifications from catalogue"
    # )
    match_score: Literal["EXCELLENT", "GOOD", "PARTIAL", "POOR", "NONE", "ALTERNATIVE"] = Field(
        description="Quality of the match. ALTERNATIVE = correct dimensions but different material"
    )
    dimension_match: Optional[str] = Field(
        default=None,
        description="How dimensions were matched (e.g., 'd=280 exact match')",
    )
    source_page: Optional[int] = Field(default=None, description="Catalogue page")
    confidence: float = Field(
        default=0.0, description="Confidence score 0-1", ge=0.0, le=1.0
    )
    # Domain-aware matching fields
    product_family: Optional[str] = Field(
        default=None, description="Product family: VEE-Easyfit, VKD DualBlock, FRIALEN, etc."
    )
    connection_type_matched: Optional[str] = Field(
        default=None, description="Connection type from catalogue: Klebemuffe, Klebestutzen, etc."
    )
    d_matched: Optional[int] = Field(
        default=None, description="Matched outer diameter (d/da) value in mm"
    )
    dn_verified: Optional[bool] = Field(
        default=None, description="For valves: Was DN verified against catalogue row?"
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


class ProductSearchEvaluation(BaseModel):
    """Evaluation of search STRATEGY quality for a single product"""

    product_name: str = Field(description="Product name from RFP")
    position_number: Optional[str] = Field(default=None)

    # Search strategy evaluation (NOT match outcome)
    search_strategy_quality: Literal["THOROUGH", "ADEQUATE", "INSUFFICIENT", "LAZY"] = (
        Field(description="Quality of the search effort, not the match outcome")
    )
    search_attempts_observed: int = Field(
        default=0, description="Number of distinct search attempts"
    )

    # Outcome (separate from strategy quality)
    match_found: bool = Field(
        default=False, description="Was a catalogue match found?"
    )
    match_justified: bool = Field(
        default=True,
        description="If no match, was the search effort sufficient to conclude product isn't in catalogue?",
    )

    # Actionable feedback (only if strategy was INSUFFICIENT or LAZY)
    issues: List[str] = Field(
        default=[], description="What was wrong with the search strategy"
    )
    untried_plan_queries: List[str] = Field(
        default=[], description="Queries from extraction plan that weren't attempted"
    )
    suggested_new_queries: List[str] = Field(
        default=[], description="New query suggestions from evaluator"
    )
    reasoning: str = Field(default="", description="Explanation of the evaluation")


class EnhancedEvaluationScore(BaseModel):
    """Evaluation focused on search strategy quality and completeness"""

    overall_score: float = Field(ge=0.0, le=1.0)
    passed: bool = Field(description="True if search strategy was adequate overall")

    # Completeness tracking
    products_in_plan: int = Field(default=0, description="Total products identified in plan")
    products_processed: int = Field(default=0, description="Products actually processed")
    completeness_ratio: float = Field(default=0.0, ge=0.0, le=1.0, description="processed/plan ratio")
    missing_products: List[str] = Field(default=[], description="Position numbers not processed")

    # Per-product breakdown
    product_evaluations: List[ProductSearchEvaluation] = Field(default=[])

    # Only products where search strategy needs improvement
    products_with_insufficient_search: List[str] = Field(
        default=[], description="Products where search effort was inadequate"
    )

    # Actionable guidance for retry
    priority_actions: List[str] = Field(
        default=[], description="Specific actions to take on retry, in priority order"
    )
    summary_feedback: str = Field(
        default="", description="Concise actionable summary"
    )


class SimpleEvaluationScore(BaseModel):
    """Simplified evaluation focusing on search effort and match accuracy only.

    No hard failure conditions - uses threshold-based pass/fail logic.
    """

    passed: bool = Field(description="True if overall_score >= 0.7")
    search_effort_score: float = Field(
        ge=0.0, le=1.0,
        description="Quality of search attempts (2+ queries, appropriate terms)"
    )
    match_accuracy_score: float = Field(
        ge=0.0, le=1.0,
        description="Accuracy of matches found (correct dimensions, justified scores)"
    )
    overall_score: float = Field(
        ge=0.0, le=1.0,
        description="Average of search_effort and match_accuracy"
    )
    feedback: str = Field(
        description="Concise actionable feedback for retry (2-3 sentences max)"
    )
