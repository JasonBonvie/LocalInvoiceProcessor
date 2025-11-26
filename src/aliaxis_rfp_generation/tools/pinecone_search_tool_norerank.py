import os
from typing import Type

from openai import OpenAI
from pinecone import Pinecone
from pydantic import BaseModel, Field

from crewai.tools import BaseTool


class PineconeSearchToolInput(BaseModel):
    """Input schema for PineconeSearchTool."""

    query: str = Field(
        ...,
        description="The search query text to find similar items in the Pinecone vector database. "
        "This will be converted to an embedding and used for semantic similarity search.",
    )


class PineconeSearchTool(BaseTool):
    name: str = "Pinecone Vector Search"
    description: str = (
        "Performs semantic vector similarity search over a Pinecone index. "
        "Searches for the top 5 most similar items to the provided query text. "
        "Returns results with similarity scores and metadata. "
        "Useful for finding relevant products, documents, or items based on semantic meaning."
    )
    args_schema: Type[BaseModel] = PineconeSearchToolInput

    def _run(self, query: str) -> str:
        """
        Execute vector similarity search in Pinecone.

        Args:
            query: The search query text

        Returns:
            Formatted string containing top 5 search results with scores and metadata
        """
        try:
            # Initialize clients
            pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
            index = pc.Index(host=os.getenv("PINECONE_INDEX_HOST"))
            openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

            # Generate embedding for the query using OpenAI
            response = openai_client.embeddings.create(
                input=query, model="text-embedding-3-large"
            )
            query_embedding = response.data[0].embedding

            # Search Pinecone index
            results = index.query(
                namespace="default",
                vector=query_embedding,
                top_k=5,
                include_metadata=True,
            )

            # Format results
            if not results.matches:
                return "No results found for the given query."

            output_lines = [f"Found {len(results.matches)} results for query: '{query}'\n"]

            for idx, match in enumerate(results.matches, 1):
                output_lines.append(f"\n--- Result {idx} ---")
                output_lines.append(f"Score: {match.score:.4f}")
                output_lines.append(f"ID: {match.id}")

                # Include metadata if available
                if match.metadata:
                    output_lines.append("Metadata:")
                    for key, value in match.metadata.items():
                        output_lines.append(f"  - {key}: {value}")

            return "\n".join(output_lines)

        except Exception as e:
            return f"Error performing Pinecone search: {str(e)}"
