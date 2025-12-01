import os
from typing import Type

from crewai.tools import BaseTool
from openai import OpenAI
from pinecone import Pinecone
from pydantic import BaseModel, Field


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
        "Performs semantic vector similarity search over a Pinecone index with reranking. "
        "Uses a two-stage retrieval process: first retrieves top_k candidates via vector search, "
        "then reranks them using Cohere rerank-3.5 for improved relevance. "
        "Returns the top_n most relevant results with rerank scores and metadata. "
        "Useful for finding relevant products, documents, or items based on semantic meaning."
    )
    args_schema: Type[BaseModel] = PineconeSearchToolInput

    def _run(
        self,
        query: str,
        top_k: int = 20,
        top_n: int = 5,
    ) -> str:
        """
        Execute two-stage vector similarity search with reranking in Pinecone.

        Args:
            query: The search query text

        Returns:
            Formatted string containing reranked search results with scores and metadata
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

            # Stage 1: Initial vector search to get candidates
            results = index.query(
                namespace="default",
                vector=query_embedding,
                top_k=20,
                include_metadata=True,
            )

            if not results.matches:
                return "No results found for the given query."

            # Prepare documents for reranking
            documents = []
            for match in results.matches:
                doc = {"id": match.id}
                if match.metadata:
                    doc.update(match.metadata)
                documents.append(doc)

            # Check if documents have the rerank field
            valid_docs = [doc for doc in documents if "text" in doc]

            # Stage 2: Rerank using Cohere rerank-3.5
            ranked_results = pc.inference.rerank(
                model="cohere-rerank-3.5",
                query=query,
                documents=valid_docs,
                top_n=top_n,
                rank_fields=["text"],
                return_documents=True,
            )

            # Format reranked results
            output_lines = [
                f"Found {len(ranked_results.data)} results for query: '{query}' "
                f"(reranked from {len(valid_docs)} candidates with cohere-rerank-3.5)\n"
            ]

            for idx, item in enumerate(ranked_results.data, 1):
                output_lines.append(f"\n--- Result {idx} ---")
                output_lines.append(f"Rerank Score: {item.score:.6f}")

                # Convert Document object to dict for easier access
                doc_dict = item.document.to_dict()
                output_lines.append(f"ID: {doc_dict.get('id', 'N/A')}")

                # Include document fields (metadata)
                output_lines.append("Metadata:")
                for key, value in doc_dict.items():
                    if key != "id":  # Skip id as it's already shown
                        # Truncate long values for readability
                        str_value = str(value)
                        if len(str_value) > 500:
                            str_value = str_value[:500] + "..."
                        output_lines.append(f"  - {key}: {str_value}")

            return "\n".join(output_lines)

        except Exception as e:
            return f"Error performing Pinecone search with reranking: {str(e)}"
