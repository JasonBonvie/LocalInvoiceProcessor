#!/usr/bin/env python
import asyncio
import json
import os
import shutil

from crewai import LLM, Agent
from crewai.flow import Flow, listen, start

# from crewai.rag.qdrant.config import QdrantConfig
from crewai_tools import QdrantVectorSearchTool
from crewai_tools.tools.qdrant_vector_search_tool.qdrant_search_tool import QdrantConfig
from pydantic import BaseModel, Field

from aliaxis_rfp_generation.llm_eval import evaluate_agent_output
from aliaxis_rfp_generation.prompt_templates import (
    EXTRACTION_TASK_PROMPT,
    PLAN_GENERATION_PROMPT,
)
from aliaxis_rfp_generation.types import RFPExtractionResult

# from aliaxis_rfp_generation.crews.extraction_agent.extraction_agent import (
#     ExtractionAgent,
# )
from aliaxis_rfp_generation.utils.excel_export import flatten_to_excel
from aliaxis_rfp_generation.utils.s3 import (
    generate_processed_s3_uri,
    upload_s3_file,
)
from aliaxis_rfp_generation.utils.unstructured_chunking import ChunkPdf


class RfpGenerationState(BaseModel):
    rfp_path_s3_uri: str = "s3://crewai-fde/nicola/customer_aliaxis_rfp_automation/Germany/Willich, Industriestraße und Stichwege/LV-Baustoffe.pdf"
    extraction_plan: str = ""
    extraction_results: str = ""
    full_extraction_results: list[RFPExtractionResult] = Field(
        default=[],
        description="Full extraction results as a list of matched products with their details",
    )


class RFPGenerationFlow(Flow[RfpGenerationState]):
    qdrant_tool = QdrantVectorSearchTool(
        qdrant_config=QdrantConfig(
            qdrant_url=os.getenv("QDRANT_URL"),
            qdrant_api_key=os.getenv("QDRANT_KEY"),
            collection_name=os.getenv("QDRANT_COLLECTION_NAME"),
        ),
    )

    async def run_agent_with_semaphore(self, agent, task, response_format, semaphore):
        async with semaphore:
            try:
                result = await agent.kickoff_async(
                    task, response_format=response_format
                )
                return result.pydantic
            except Exception:
                return None

    async def generate_plan(self, chunk_data, language, idx):
        """Generate extraction plan for a single chunk"""
        loop = asyncio.get_event_loop()
        plan = await loop.run_in_executor(
            None,
            lambda: self.llm_planning.call(
                PLAN_GENERATION_PROMPT.format(language=language, chunk_data=chunk_data)
            ),
        )
        print(f"Plan generated for chunk {idx}")
        return (chunk_data, plan)

    # Initialize LLMs
    llm_planning = LLM(
        model="anthropic/claude-haiku-4-5",
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        temperature=0.3,
        max_tokens=60000,
    )
    llm_extraction = LLM(
        model="anthropic/claude-sonnet-4-5",
        api_key=os.getenv("ANTHROPIC_API_KEY"),
        temperature=0.3,
        max_tokens=60000,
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
    # async def analyze_chunks(self, chunks):
    #     """Analyze each chunk to extract product requirements asynchronously with max 3 concurrent agents"""
    #     language = "German"
    #     semaphore = asyncio.Semaphore(3)
    #     os.makedirs("tmp", exist_ok=True)

    #     # Generate plans for all chunks asynchronously
    #     plan_tasks = [
    #         self.generate_plan(chunk_data, language, idx)
    #         for idx, chunk_data in enumerate(chunks)
    #     ]
    #     chunk_plans = await asyncio.gather(*plan_tasks)

    #     tasks = []
    #     for chunk_data, plan in chunk_plans:
    #         agent = Agent(
    #             role="Product Requirements Analyst",
    #             goal="Identify and match RFP product requirements with catalogue items",
    #             backstory="Expert in analyzing technical specifications and matching products based on compliance requirements.",
    #             verbose=True,
    #             tools=[self.qdrant_tool],
    #             guardrail=evaluate_agent_output(
    #                 chunk_text=chunk_data,
    #                 extraction_plan=plan,
    #                 threshold=0.7,
    #             ),
    #             guardrail_max_retries=4,
    #             llm=self.llm_extraction,
    #         )
    #         task = EXTRACTION_TASK_PROMPT.format(plan=plan, chunk_data=chunk_data)
    #         tasks.append(
    #             self.run_agent_with_semaphore(
    #                 agent, task, RFPExtractionResult, semaphore
    #             )
    #         )

    #     if tasks:
    #         results = await asyncio.gather(*tasks)

    #         # Filter None values and track statistics
    #         failed_chunks = []

    #         for idx, result in enumerate(results):
    #             if result is not None:
    #                 self.state.full_extraction_results.append(result)
    #             else:
    #                 failed_chunks.append(idx)

    #         # Save extraction results to JSON
    #         try:
    #             os.makedirs("tmp", exist_ok=True)
    #             json_data = [
    #                 result.model_dump() for result in self.state.full_extraction_results
    #             ]

    #             with open(
    #                 "tmp/full_extraction_results.json", "w", encoding="utf-8"
    #             ) as f:
    #                 json.dump(json_data, f, indent=2, ensure_ascii=False, default=str)

    #             print(
    #                 f"✓ Saved {len(json_data)} extraction results to tmp/full_extraction_results.json"
    #             )
    #         except Exception as e:
    #             print(f"⚠ Failed to save extraction results to JSON: {e}")

    #     return self.state.model_dump()

    # @listen(analyze_chunks)
    # def flatten_extraction_results(self):
    #     """Flatten the extraction results into an excel sheet"""
    #     return flatten_to_excel(
    #         json_file_path="tmp/full_extraction_results.json",
    #         excel_file_path="tmp/extraction_results.xlsx",
    #     )

    # @listen(flatten_extraction_results)
    @start()
    def push_to_s3(self):
        """Push the extraction results to S3"""

        # Generate target S3 URI from original RFP path
        target_s3_uri = generate_processed_s3_uri(self.state.rfp_path_s3_uri)

        # Path to the local Excel file (created by flatten_extraction_results)
        local_excel_path = "tmp/extraction_results.xlsx"

        # Upload to S3
        uploaded_uri = upload_s3_file(local_excel_path, target_s3_uri)

        print(f"✓ Extraction results uploaded to: {uploaded_uri}")

        return {
            "original_rfp": self.state.rfp_path_s3_uri,
            "processed_file": uploaded_uri,
            "status": "success",
        }

    # @listen(flatten_extraction_results)
    # def cleanup(self):
    #     """Cleanup temporary files"""
    #     if os.path.exists("tmp"):
    #         shutil.rmtree("tmp")


def kickoff():
    poem_flow = RFPGenerationFlow(tracing=True)
    poem_flow.kickoff()


def plot():
    poem_flow = RFPGenerationFlow()
    poem_flow.plot()


if __name__ == "__main__":
    kickoff()

    # @listen(extract_pdf_data)
    # def test_evaluate_agent_output(self, chunks):
    #     """Test extraction with only chunk 6"""
    #     # Check if we have at least 7 chunks (index 6)
    #     if len(chunks) <= 6:
    #         print(
    #             f"Warning: Only {len(chunks)} chunks available. Using last chunk instead."
    #         )
    #         chunk_index = len(chunks) - 1
    #     else:
    #         chunk_index = 6

    #     # Get chunk 6 (or last available chunk)
    #     chunk_data = chunks[chunk_index]
    #     print(f"Testing with chunk {chunk_index}")
    #     print(f"Chunk text preview: {chunk_data['chunk_text'][:500]}...")

    #     # Generate extraction plan for this chunk
    #     language = "German"  # Assuming German based on the PDF
    #     print("Generating extraction plan...")
    #     plan = self.llm_planning.call(
    #         PLAN_GENERATION_PROMPT.format(
    #             language=language,
    #             chunk_data=json.dumps(chunk_data, ensure_ascii=False, indent=2),
    #         )
    #     )

    #     # Save plan for inspection
    #     os.makedirs("tmp", exist_ok=True)
    #     with open("tmp/extraction_plan_chunk_6.md", "w", encoding="utf-8") as f:
    #         f.write(plan)
    #     print("Extraction plan saved to tmp/extraction_plan_chunk_6.md")

    #     # Create extraction agent with guardrail
    #     agent = Agent(
    #         role="Product Requirements Analyst",
    #         goal="Identify and match RFP product requirements with catalogue items",
    #         backstory="Expert in analyzing technical specifications and matching products based on compliance requirements.",
    #         verbose=True,
    #         tools=[self.qdrant_tool],
    #         guardrail=evaluate_agent_output(
    #             chunk_text=json.dumps(chunk_data, ensure_ascii=False),
    #             extraction_plan=plan,
    #             threshold=0.7,
    #         ),
    #         guardrail_max_retries=4,
    #         llm=self.llm_extraction,
    #     )

    #     # Format the extraction task
    #     task = EXTRACTION_TASK_PROMPT.format(
    #         plan=plan, chunk_data=json.dumps(chunk_data, ensure_ascii=False, indent=2)
    #     )

    #     print("Executing extraction...")
    #     result = agent.kickoff(task, response_format=RFPExtractionResult)

    #     print("=" * 80)
    #     print("EXTRACTION RESULT:")
    #     print("=" * 80)
    #     print(result.pydantic)

    # return result.pydantic
