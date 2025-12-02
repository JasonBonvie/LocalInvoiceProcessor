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
        "Returns up to 3 results with rerank scores. "
        "\n\n"
        "WICHTIG - PRODUKTFAMILIEN VERIFIZIEREN:\n"
        "1. Durchsuche ALLE Ergebnisse, nicht nur das erste!\n"
        "2. Für PE-Bogen: Prüfe Commercial Code (GBE/GKE = formgespritzt, SBE = gedrückt)\n"
        "3. Standard-RFPs benötigen GBE/GKE (PE 11.94.517), NICHT SBE (PE 19.93.517)\n"
        "4. Prüfe SDR-Klasse: PN10 = SDR17, PN16 = SDR11\n"
        "\n"
        "BESTE SUCHSTRATEGIE für PE-Fittings:\n"
        "- Commercial Code: 'GBE17500' (bestes Ergebnis)\n"
        "- Product Code: 'PE 11.94.517 d500'\n"
        "- Mit Herstellung: 'Bogen 90 PE SDR17 d500 kurz formgespritzt'\n"
    )
    args_schema: Type[BaseModel] = PineconeSearchToolInput

    def _run(
        self,
        query: str,
        top_k: int = 30,
        top_n: int = 3,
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
                top_k=top_k,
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

                # Include only essential document fields (text and table_as_html)
                output_lines.append("Content:")
                for key in ("text", "table_as_html"):
                    if key in doc_dict and doc_dict[key]:
                        output_lines.append(f"  {doc_dict[key]}")

            return "\n".join(output_lines)

        except Exception as e:
            return f"Error performing Pinecone search with reranking: {str(e)}"
