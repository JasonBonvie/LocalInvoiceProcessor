#!/usr/bin/env python
import json
import os
from typing import List, Literal

from crewai import LLM, Agent
from crewai.flow import Flow, listen, start

# from crewai.rag.qdrant.config import QdrantConfig
from crewai_tools import QdrantVectorSearchTool
from crewai_tools.tools.qdrant_vector_search_tool.qdrant_search_tool import QdrantConfig
from pydantic import BaseModel, Field

from aliaxis_rfp_generation.guardrail import OpikGuardrail
from aliaxis_rfp_generation.prompt_templates import (
    EXTRACTION_TASK_PROMPT,
    PLAN_GENERATION_PROMPT,
)

# from aliaxis_rfp_generation.crews.extraction_agent.extraction_agent import (
#     ExtractionAgent,
# )
from aliaxis_rfp_generation.utils.unstructured_chunking import ChunkPdf


class ProductSpecs(BaseModel):
    name: str = Field(description="Name of the specification")
    value: str = Field(description="Value of the specification")


class ProductDetails(BaseModel):
    product_name: str = Field(
        description="Product name in original language as described in the RFP"
    )
    product_description: str = Field(
        description="Product type in original language as described in the RFP"
    )
    specifications: List[ProductSpecs] = Field(
        description="All technical specifications and requirements as described in the RFP"
    )
    quantity: int = Field(
        description="Quantity or any type of measurement of the product like units or length or area or volume or weight or etc."
    )
    quantity_measurement: str = Field(
        description="Unit of measurement of the quantity like units or length or area or volume or weight or etc."
    )


class MatchedProductDetails(BaseModel):
    rfp_product_details: ProductDetails = Field(
        description="Product details as described in the RFP"
    )
    aliaxis_product_name: str = Field(
        description="Product name in original language as described in the Aliaxis catalogue"
    )
    aliaxis_product_description: str = Field(
        description="Product type in original language as described in the Aliaxis catalogue"
    )
    aliaxis_specifications: List[str] = Field(
        description="All technical specifications as described in the Aliaxis catalogue"
    )
    aliaxis_product_sku: List[str] = Field(
        description="SKU of the product in the Aliaxis catalogue corresponding to the Best.-Nr. (SKU)"
    )
    aliaxis_product_specs: List[ProductSpecs] = Field(
        description="All technical specifications as described in the Aliaxis catalogue corresponding to the specifications in the RFP"
    )
    gaps: List[str] = Field(
        description="List of gaps between the specifications in the RFP and the specifications in the Aliaxis catalogue"
    )
    match_score: Literal["EXCELLENT", "GOOD", "PARTIAL", "POOR", "NONE"] = Field(
        description="Score of the match between the specifications in the RFP and the specifications in the Aliaxis catalogue based on the retrieved data and the gaps identified"
    )


class RFPExtractionProducts(BaseModel):
    products: List[MatchedProductDetails] = Field(
        description="List of matched products with their details"
    )


class RfpGenerationState(BaseModel):
    rfp_path_s3_uri: str = "s3://crewai-fde/nicola/customer_aliaxis_rfp_automation/Germany/Willich, Industriestraße und Stichwege/LV-Baustoffe.pdf"
    extraction_plan: str = ""
    extraction_results: str = ""
    # query: str = "Extract all product requests and specifications from the RFP document"


class RFPGenerationFlow(Flow[RfpGenerationState]):
    opik_guardrail = OpikGuardrail()

    qdrant_tool = QdrantVectorSearchTool(
        qdrant_config=QdrantConfig(
            qdrant_url=os.getenv("QDRANT_URL"),
            qdrant_api_key=os.getenv("QDRANT_KEY"),
            collection_name=os.getenv("QDRANT_COLLECTION_NAME"),
        ),
    )

    # @start()
    # def extract_pdf_data(self):
    #     """Extract pdf downloading from s3 and chunking it into chunks"""

    #     # Initialize the chunk processor
    #     chunk_processor = ChunkPdf()

    #     # Process the PDF and get chunks with full metadata
    #     chunks = chunk_processor.chunk_pdf(self.state.rfp_path_s3_uri)

    #     print(f"Successfully processed {len(chunks)} chunks")
    #     print(f"Chunks saved to: {chunk_processor.output_dir}")

    #     return chunks

    # @listen(extract_pdf_data)
    @start()
    def analyze_chunks(self):
        """Analyze each chunk to extract product requirements"""

        language = "German"  # Default, can be made dynamic based on content

        with open("tmp/chunks/LV-Baustoffe_chunk_5.json", "r", encoding="utf-8") as f:
            chunk_data = json.load(f)

        llm_planning = LLM(
            # model="anthropic/claude-sonnet-4-5",
            model="anthropic/claude-haiku-4-5",
            api_key=os.getenv("ANTHROPIC_API_KEY"),
            temperature=0.3,
            max_tokens=4096,
        )
        response = llm_planning.call(
            PLAN_GENERATION_PROMPT.format(language=language, chunk_data=chunk_data)
        )
        print(response)
        self.state.extraction_plan = response

        output_dir = "tmp"
        os.makedirs(output_dir, exist_ok=True)
        with open(
            os.path.join(output_dir, "extraction_plan.md"), "w", encoding="utf-8"
        ) as f:
            f.write(response)

        llm_extraction = LLM(
            model="anthropic/claude-sonnet-4-5",
            api_key=os.getenv("ANTHROPIC_API_KEY"),
            temperature=0.3,
            max_tokens=4096,
        )

        rfp_extraction_agent = Agent(
            role="Product Requirements Analyst",
            goal="Identify and match RFP product requirements with catalogue items",
            backstory="Expert in analyzing technical specifications and matching products based on compliance requirements.",
            verbose=True,
            tools=[self.qdrant_tool],
            mcps=[f"https://mcp.firecrawl.dev/{os.getenv('FIRECRAWL_API_KEY')}/v2/mcp"],
            guardrail=self.opik_guardrail.create_guardrail_function(
                chunk_text=chunk_data,
                extraction_plan=self.state.extraction_plan,
            ),
            guardrail_max_retries=7,
            llm=llm_extraction,
        )

        task = EXTRACTION_TASK_PROMPT.format(
            plan=self.state.extraction_plan, chunk_data=chunk_data
        )

        result = rfp_extraction_agent.kickoff(
            task, response_format=RFPExtractionProducts
        )

        print("extarction_results: ", result)

        self.state.extraction_results = result

        return self.state.model_dump()


def kickoff():
    poem_flow = RFPGenerationFlow(tracing=True)
    poem_flow.kickoff()


def plot():
    poem_flow = RFPGenerationFlow()
    poem_flow.plot()


if __name__ == "__main__":
    kickoff()
