import json
from typing import Any, Dict, Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class ChunkReaderInput(BaseModel):
    """Input schema for ChunkReaderTool."""

    chunk_data: str = Field(
        ...,
        description="JSON string or dictionary containing chunk data with content and metadata",
    )


class ChunkReaderTool(BaseTool):
    """Tool for reading and parsing document chunks with metadata."""

    name: str = "chunk_reader"
    description: str = (
        "Reads and parses chunk data with metadata. "
        "Use this tool to extract content, metadata, document ID, and page numbers from chunk data."
    )
    args_schema: Type[BaseModel] = ChunkReaderInput

    def _run(self, chunk_data: str) -> Dict[str, Any]:
        """Parse chunk JSON and return structured data with comprehensive error handling."""
        try:
            # Parse JSON if string, otherwise use as-is
            data = json.loads(chunk_data) if isinstance(chunk_data, str) else chunk_data

            # Validate data structure
            if not isinstance(data, dict):
                return {
                    "error": "Invalid chunk data format. Expected dictionary.",
                    "content": "",
                    "metadata": {},
                    "document_id": "",
                    "pages": [],
                }

            # Extract and structure the data
            return {
                "content": data.get("content", ""),
                "metadata": data.get("metadata", {}),
                "document_id": data.get("metadata", {}).get("document_id", ""),
                "pages": data.get("metadata", {}).get("page_numbers", []),
            }
        except json.JSONDecodeError as e:
            return {
                "error": f"Failed to parse JSON: {str(e)}",
                "content": "",
                "metadata": {},
                "document_id": "",
                "pages": [],
            }
        except Exception as e:
            return {
                "error": f"Chunk reader error: {str(e)}",
                "content": "",
                "metadata": {},
                "document_id": "",
                "pages": [],
            }
