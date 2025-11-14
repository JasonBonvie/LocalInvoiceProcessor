#!/usr/bin/env python
import json
import os
from random import randint
from typing import List, Optional

from crewai import LLM, Agent
from crewai.flow import Flow, listen, router, start

# from aliaxis_rfp_generation.crews.poem_crew.poem_crew import PoemCrew
from pydantic import BaseModel, Field

from aliaxis_rfp_generation.tools.chunk_reader_tool import ChunkReaderTool
from aliaxis_rfp_generation.tools.semantic_analysis_tool import SemanticAnalysisTool
from aliaxis_rfp_generation.utils.detect_language import LanguageDetector

# from aliaxis_rfp_generation.utils.openai_utils import create_openai_client
from aliaxis_rfp_generation.utils.s3 import download_s3_file
from aliaxis_rfp_generation.utils.unstructured_utils import (
    chunk_elements,
    extract_elements,
)


class ProductRequest(BaseModel):
    product_name: str = Field(description="Product name in original language")
    category: str = Field(
        description="Product category (e.g., plumbing, electrical, structural)"
    )
    specifications: List[str] = Field(description="All technical specifications")
    requirements: List[str] = Field(
        description="Performance and compliance requirements"
    )
    materials: Optional[List[str]] = Field(description="Materials mentioned")
    dimensions: Optional[List[str]] = Field(description="Dimensional specifications")
    description: str = Field(description="Complete description in original language")
    context: str = Field(description="Usage context or installation location")
    page_reference: List[int] = Field(description="Page numbers where found")


class RFPExtraction(BaseModel):
    document_id: str
    products: List[ProductRequest]
    extraction_notes: Optional[str] = Field(
        description="Any ambiguities or partial specifications noted"
    )
    # routing_options: Literal["continue", "stop"] = Field(default="", description="Whether to continue or stop the extraction process")


class RfpGenerationState(BaseModel):
    rfp_path_s3_uri: str = "s3://crewai-fde/nicola/customer_aliaxis_rfp_automation/Marocco/AO OCE/CCTP EVAC cuisine.pdf"


class PoemFlow(Flow[RfpGenerationState]):
    def __init__(self):
        super().__init__()
        # self.inner_state = InnerState()
        # self.openai_client = create_openai_client()
        self.language_detector = LanguageDetector()
        self.output_dir = "tmp/chunks"
        self.document_name = self.state.rfp_path_s3_uri.split("/")[-1].split(".")[0]

    @start()
    def extract_pdf_data(self):
        """Extract pdf downloading from s3 and chunking it into chunks"""
        pdf_path = download_s3_file(self.state.rfp_path_s3_uri, local_dir="tmp")
        detected_lang = self.language_detector.detect_language_from_pdf(pdf_path)
        elements = extract_elements(pdf_path, languages=[detected_lang])
        document_id = self.document_name
        chunks = chunk_elements(elements, document_id=document_id)
        os.makedirs(self.output_dir, exist_ok=True)

        for chunk in chunks:
            chunk_filename = (
                f"{self.document_name}_chunk_{chunk.metadata.chunk_index}.json"
            )
            chunk_path = os.path.join(self.output_dir, chunk_filename)

            # Save as JSON with both content and metadata
            with open(chunk_path, "w", encoding="utf-8") as f:
                json.dump(chunk.to_dict(), f, indent=2, ensure_ascii=False)

        return chunks

    @router(extract_pdf_data)
    def route_flow(self):
        a = randint(1, 10)

        if a < 5:
            return "proceed"
        else:
            return "stop"

    @listen("proceed")
    def proceed_execution(self):
        """Proceed with the execution of the flow"""
        pass

    @listen("stop")
    def stop_execution(self):
        """Stop the execution of the flow"""
        pass

    # @listen(extract_pdf_data)
    # def analyze_chunks(self, chunks):
    #     """Analyze each chunk to extract product requirements"""
    #     all_extractions = []

    #     chunk_reader_agent = Agent(
    #         role="RFP Product Requirements Analyst",
    #         goal="Extract all product requests and specifications from RFP document chunks",
    #         tools=[ChunkReaderTool(), SemanticAnalysisTool()],
    #         backstory="Expert in analyzing procurement documents and identifying product requirements",
    #     )

    #     # Process each chunk
    #     for chunk in chunks:
    #         chunk_dict = chunk.to_dict()

    #         query = f"""
    #         Analyze this RFP chunk and extract ALL product requests with their complete specifications.

    #         Use the chunk_reader tool to parse this chunk data: {json.dumps(chunk_dict)}

    #         After parsing, extract:
    #         1. EVERY product, material, equipment, or system mentioned
    #         2. Complete technical specifications for each
    #         3. All requirements (performance, compliance, design)
    #         4. Original language and technical terminology
    #         5. Context where each product will be used

    #         Focus areas:
    #         - Hygiene/sanitary equipment specifications
    #         - Construction materials and methods
    #         - Performance and maintenance requirements
    #         - Any standards or certifications mentioned

    #         Be exhaustive - even partially described products should be captured.
    #         """

    #         result = chunk_reader_agent.kickoff(query, response_format=RFPExtraction)
    #         print(
    #             f"Extraction results for chunk {chunk.metadata.chunk_index}: {result.pydantic}"
    #         )
    #         all_extractions.append(result.pydantic)

    #     return all_extractions


def kickoff():
    poem_flow = PoemFlow()
    poem_flow.kickoff()


def plot():
    poem_flow = PoemFlow()
    poem_flow.plot()


if __name__ == "__main__":
    kickoff()
