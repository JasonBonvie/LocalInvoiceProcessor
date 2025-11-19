#!/usr/bin/env python
import json
import os
from typing import List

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


class ProductRequest(BaseModel):
    product_name: str = Field(description="Product name in original language")
    product_description: str = Field(description="Product type in original language")
    specifications: List[str] = Field(description="All technical specifications")
    requirements: List[str] = Field(
        description="Performance and compliance requirements"
    )


class RFPExtraction(BaseModel):
    document_id: str
    products: List[ProductRequest]
    # routing_options: Literal["continue", "stop"] = Field(default="", description="Whether to continue or stop the extraction process")


class RfpGenerationState(BaseModel):
    rfp_path_s3_uri: str = "s3://crewai-fde/nicola/customer_aliaxis_rfp_automation/Germany/Willich, Industriestraße und Stichwege/LV-Baustoffe.pdf"
    extraction_plan: str = ""
    extraction_results: str = ""
    # query: str = "Extract all product requests and specifications from the RFP document"


class RFPGenerationFlow(Flow[RfpGenerationState]):
    # def __init__(self):
    #     super().__init__()
    # self.inner_state = InnerState()
    # self.openai_client = create_openai_client()
    # self.language_detector = LanguageDetector()
    # self.output_dir = "tmp/chunks"
    # self.document_name = self.state.rfp_path_s3_uri.split("/")[-1].split(".")[0]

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

        with open("tmp/chunks/LV-Baustoffe_chunk_0.json", "r", encoding="utf-8") as f:
            chunk_data = json.load(f)

        llm_planning = LLM(
            # model="anthropic/claude-sonnet-4-5",
            model="anthropic/claude-haiku-4-5",
            api_key=os.getenv("ANTHROPIC_API_KEY"),
            temperature=0.3,
            max_tokens=4096,
        )
        response = llm_planning.call(
            # f"Generate a plan to extract product requirements from the following chunks: {chunk_data} considering the original language of the document: {language}"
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
            guardrail=self.opik_guardrail.create_guardrail_function(
                chunk_text=chunk_data,
                extraction_plan=self.state.extraction_plan,
            ),
            llm=llm_extraction,
        )

        task = EXTRACTION_TASK_PROMPT.format(
            plan=self.state.extraction_plan, chunk_data=chunk_data
        )

        result = rfp_extraction_agent.kickoff(task)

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
