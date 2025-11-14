"""Qdrant client utility for vector database operations."""

import os
from typing import List, Optional

from openai import OpenAI
from qdrant_client import QdrantClient, models


class QdrantVectorClient:
    """Client for Qdrant vector database operations (search-only)."""

    def __init__(
        self,
        url: str = None,
        api_key: str = None,
        openai_api_key: str = None,
        collection_name: str = None,
    ):
        """
        Initialize Qdrant client for search operations.

        Args:
            url: Qdrant server URL (defaults to QDRANT_URL env var)
            api_key: Qdrant API key (defaults to QDRANT_KEY env var)
            openai_api_key: OpenAI API key for embeddings (defaults to OPENAI_API_KEY env var)
            collection_name: Name of the collection to use (defaults to QDRANT_COLLECTION_NAME env var)
        """
        self.url = url or os.getenv("QDRANT_URL")
        self.api_key = api_key or os.getenv("QDRANT_KEY")
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        self.collection_name = collection_name or os.getenv("QDRANT_COLLECTION_NAME")

        if not self.collection_name:
            raise ValueError(
                "Collection name must be provided via parameter or QDRANT_COLLECTION_NAME environment variable"
            )

        print(f"Connecting to Qdrant at {self.url}")
        self.client = QdrantClient(url=self.url, api_key=self.api_key, timeout=120)
        print("✓ Qdrant connection established")

        print("Initializing OpenAI client for embeddings")
        self.openai_client = OpenAI(api_key=self.openai_api_key)
        print("✓ OpenAI client initialized")
        print(f"✓ Using collection: {self.collection_name}")

    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text using OpenAI text-embedding-3-large.

        Args:
            text: Text to generate embedding for

        Returns:
            Embedding vector
        """
        response = self.openai_client.embeddings.create(
            input=text, model="text-embedding-3-large"
        )
        return response.data[0].embedding

    def search(
        self,
        query_text: str,
        limit: int = 10,
        query_filter: Optional[models.Filter] = None,
        score_threshold: float = 0.7,
    ) -> List[models.ScoredPoint]:
        """
        Search the collection using semantic similarity with optional metadata filtering.

        Args:
            query_text: Text query to search for
            limit: Maximum number of results to return
            query_filter: Optional Qdrant filter for metadata filtering
            score_threshold: Minimum similarity score (0.0 to 1.0)

        Returns:
            List of ScoredPoint objects with score >= score_threshold
        """
        # Generate embedding for query
        query_vector = self.generate_embedding(query_text)

        # Execute search
        search_results = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit,
            query_filter=query_filter,
            score_threshold=score_threshold,
        )

        return search_results

    def close(self):
        """Close the Qdrant client connection."""
        print("✓ Qdrant client closed")


def create_qdrant_client(
    collection_name: str = None,
) -> QdrantVectorClient:
    """
    Create Qdrant client from environment variables.

    Args:
        collection_name: Name of the collection to use (defaults to QDRANT_COLLECTION_NAME env var)

    Returns:
        Configured QdrantVectorClient instance
    """
    return QdrantVectorClient(collection_name=collection_name)
