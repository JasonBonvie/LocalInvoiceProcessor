"""Qdrant search tool for CrewAI agents."""

from typing import List, Optional, Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from qdrant_client import models

from aliaxis_rfp_generation.clients.qdrant_client import create_qdrant_client


class QdrantSearchInput(BaseModel):
    """Input schema for Qdrant search tool."""

    query_text: str = Field(
        ...,
        description="Semantic search query to find relevant chunks in the document collection",
    )
    limit: int = Field(
        default=10,
        description="Maximum number of results to return (1-50)",
        ge=1,
        le=50,
    )
    score_threshold: float = Field(
        default=0.7,
        description="Minimum similarity score threshold (0.0 to 1.0). Higher values return more relevant results.",
        ge=0.0,
        le=1.0,
    )

    # Optional metadata filters
    # NOTE: is_table filter removed - Qdrant collection doesn't have index for this field
    # is_table: Optional[bool] = Field(
    #     None,
    #     description="Filter by content type: True for table chunks, False for text chunks, None for both",
    # )
    document_name: Optional[str] = Field(
        None,
        description="Exact document name to search within (e.g., 'Aliaxis_Infrastruktur_Katalog_2025V2')",
    )
    product_families: Optional[List[str]] = Field(
        None,
        description="List of product families to filter by (e.g., ['FRIALEN Sicherheitsfittings']). Matches any of the provided families.",
    )
    material_types: Optional[List[str]] = Field(
        None,
        description="List of material types to filter by (e.g., ['PE-HD', 'PE 100']). Matches any of the provided materials.",
    )
    page_number_min: Optional[int] = Field(
        None,
        description="Minimum page number to search from (inclusive)",
        ge=1,
    )
    page_number_max: Optional[int] = Field(
        None,
        description="Maximum page number to search to (inclusive)",
        ge=1,
    )
    section_type: Optional[str] = Field(
        None,
        description="Section type filter: 'table', 'text', or 'mixed'",
    )
    content_type: Optional[str] = Field(
        None,
        description="Content type filter: 'table' or 'text'",
    )
    section_title: Optional[str] = Field(
        None,
        description="Search for chunks within sections containing this text in the title",
    )


class QdrantSearchTool(BaseTool):
    """Tool for searching the Qdrant vector database with optional metadata filtering."""

    name: str = "Qdrant Product Catalog Search"
    description: str = (
        "Searches the Aliaxis product catalog using semantic similarity. "
        "Use this tool to find product specifications, technical details, installation instructions, "
        "material information, and other product-related content from the catalog. "
        "Supports optional filtering by document, page range, product family, material type, "
        "section type, and content type (table vs text). "
        "Returns detailed results with metadata including document name, page number, section title, "
        "product families, materials, and chunk summaries."
    )
    args_schema: Type[BaseModel] = QdrantSearchInput

    def __init__(self, **kwargs):
        """Initialize the tool with Qdrant client."""
        super().__init__(**kwargs)
        self._client = None

    def _get_client(self):
        """Lazy initialization of Qdrant client."""
        if self._client is None:
            self._client = create_qdrant_client()
        return self._client

    def _build_filter(
        self,
        document_name: Optional[str] = None,
        product_families: Optional[List[str]] = None,
        material_types: Optional[List[str]] = None,
        page_number_min: Optional[int] = None,
        page_number_max: Optional[int] = None,
        section_type: Optional[str] = None,
        content_type: Optional[str] = None,
        section_title: Optional[str] = None,
    ) -> Optional[models.Filter]:
        """
        Build Qdrant filter from optional parameters.

        Args:
            Various metadata filter parameters

        Returns:
            Qdrant Filter object or None if no filters specified
        """
        must_conditions = []

        # NOTE: is_table filter removed - not indexed in Qdrant
        # # Boolean filter for table/text
        # if is_table is not None:
        #     must_conditions.append(
        #         models.FieldCondition(
        #             key="is_table", match=models.MatchValue(value=is_table)
        #         )
        #     )

        # Exact match filters
        if document_name:
            must_conditions.append(
                models.FieldCondition(
                    key="document_name", match=models.MatchValue(value=document_name)
                )
            )

        if section_type:
            must_conditions.append(
                models.FieldCondition(
                    key="section_type", match=models.MatchValue(value=section_type)
                )
            )

        if content_type:
            must_conditions.append(
                models.FieldCondition(
                    key="content_type", match=models.MatchValue(value=content_type)
                )
            )

        # Array match filters (match any)
        if product_families:
            must_conditions.append(
                models.FieldCondition(
                    key="product_families",
                    match=models.MatchAny(any=product_families),
                )
            )

        if material_types:
            must_conditions.append(
                models.FieldCondition(
                    key="material_types", match=models.MatchAny(any=material_types)
                )
            )

        # Range filter for page numbers
        if page_number_min is not None or page_number_max is not None:
            range_params = {}
            if page_number_min is not None:
                range_params["gte"] = page_number_min
            if page_number_max is not None:
                range_params["lte"] = page_number_max

            must_conditions.append(
                models.FieldCondition(
                    key="page_number", range=models.Range(**range_params)
                )
            )

        # Text search in section title
        if section_title:
            must_conditions.append(
                models.FieldCondition(
                    key="section_title", match=models.MatchText(text=section_title)
                )
            )

        # Return filter only if there are conditions
        if must_conditions:
            return models.Filter(must=must_conditions)

        return None

    def _run(
        self,
        query_text: str,
        limit: int = 10,
        score_threshold: float = 0.7,
        document_name: Optional[str] = None,
        product_families: Optional[List[str]] = None,
        material_types: Optional[List[str]] = None,
        page_number_min: Optional[int] = None,
        page_number_max: Optional[int] = None,
        section_type: Optional[str] = None,
        content_type: Optional[str] = None,
        section_title: Optional[str] = None,
    ) -> str:
        """
        Execute the Qdrant search with optional metadata filtering.

        Args:
            query_text: Semantic search query
            limit: Maximum number of results
            score_threshold: Minimum similarity score
            Various optional metadata filters

        Returns:
            Formatted string with search results and metadata
        """
        try:
            # Get client
            client = self._get_client()

            # Build filter from optional parameters
            query_filter = self._build_filter(
                document_name=document_name,
                product_families=product_families,
                material_types=material_types,
                page_number_min=page_number_min,
                page_number_max=page_number_max,
                section_type=section_type,
                content_type=content_type,
                section_title=section_title,
            )

            # Execute search
            results = client.search(
                query_text=query_text,
                limit=limit,
                query_filter=query_filter,
                score_threshold=score_threshold,
            )

            # Format and return results
            return results

        except ValueError as ve:
            return f"Configuration error: {str(ve)}. Please ensure QDRANT_COLLECTION_NAME environment variable is set."

        except Exception as e:
            return f"Search error: {str(e)}. Please check your connection settings and try again."
