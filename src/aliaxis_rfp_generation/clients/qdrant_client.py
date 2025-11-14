"""Qdrant client utility for vector database operations."""

import os
import uuid
from typing import Dict, List

from openai import OpenAI
from qdrant_client import QdrantClient, models


class QdrantVectorClient:
    """Client for Qdrant vector database operations."""

    def __init__(
        self,
        url: str = None,
        api_key: str = None,
        openai_api_key: str = None,
        collection_name: str = "neo4j_graph_embeddings",
    ):
        """
        Initialize Qdrant client.

        Args:
            url: Qdrant server URL (defaults to QDRANT_URL env var)
            api_key: Qdrant API key (defaults to QDRANT_KEY env var)
            openai_api_key: OpenAI API key for embeddings (defaults to OPENAI_API_KEY env var)
            collection_name: Name of the collection to use
        """
        self.url = url or os.getenv("QDRANT_URL")
        self.api_key = api_key or os.getenv("QDRANT_KEY")
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        self.collection_name = collection_name

        print(f"Connecting to Qdrant at {self.url}")
        self.client = QdrantClient(url=self.url, api_key=self.api_key, timeout=120)
        print("✓ Qdrant connection established")

        print("Initializing OpenAI client for embeddings")
        self.openai_client = OpenAI(api_key=self.openai_api_key)
        print("✓ OpenAI client initialized")

        # Ensure collection exists
        self._ensure_collection()

    def _ensure_collection(self, vector_dimension: int = 1536):
        """
        Ensure the collection exists, create if it doesn't.

        Args:
            vector_dimension: Dimension of embedding vectors (1536 for text-embedding-3-small)
        """
        try:
            self.client.get_collection(self.collection_name)
            print(f"✓ Collection '{self.collection_name}' already exists")
        except Exception as e:
            if "Not found" in str(e) or "does not exist" in str(e):
                print(f"Creating collection '{self.collection_name}'...")
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=models.VectorParams(
                        size=vector_dimension, distance=models.Distance.COSINE
                    ),
                )
                print(f"✓ Collection '{self.collection_name}' created")
            else:
                print(f"Error checking collection: {e}")
                raise

    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text using OpenAI text-embedding-3-small.

        Args:
            text: Text to generate embedding for

        Returns:
            Embedding vector
        """
        response = self.openai_client.embeddings.create(
            input=text, model="text-embedding-3-large"
        )
        return response.data[0].embedding

    def ingest_chunk(
        self,
        nodes: List[Dict],
        relationships: List[Dict],
        chunk_text: str,
        chunk_s3_path: str,
        chunk_id: str,
    ):
        """
        Ingest chunk embedding to Qdrant with links to all extracted graph data.

        Args:
            nodes: List of node dictionaries with node_id, label, and properties
            relationships: List of relationship dictionaries
            chunk_text: The full chunk text to embed
            chunk_s3_path: S3 path of the chunk for metadata
            chunk_id: The id of the chunk
        """
        print("\nIngesting chunk to Qdrant...")
        print(
            f"  Chunk contains {len(nodes)} nodes and {len(relationships)} relationships"
        )

        # Extract node IDs and entity names for quick lookup
        node_ids = [node.get("node_id") for node in nodes]
        entity_names = [
            node.get("properties", {}).get(
                "name", f"{node.get('label', 'Entity')}_{node.get('node_id')}"
            )
            for node in nodes
        ]

        # Generate single embedding for entire chunk
        print(f"  Generating embedding for chunk ({len(chunk_text)} characters)...")
        embedding = self.generate_embedding(chunk_text)

        # Create single point for the chunk
        point = models.PointStruct(
            id=str(uuid.uuid4()),  # Qdrant point ID
            vector=embedding,
            payload={
                "chunk_text": chunk_text,
                "chunk_s3_path": chunk_s3_path,
                "chunk_id": chunk_id,
                "nodes": nodes,  # All node data from this chunk
                "relationships": relationships,  # All relationship data from this chunk
                "node_ids": node_ids,  # Quick lookup list
                "entity_names": entity_names,  # Quick lookup list
                "node_count": len(nodes),
                "relationship_count": len(relationships),
            },
        )

        # Upload to Qdrant
        self.client.upsert(collection_name=self.collection_name, points=[point])
        print(
            f"✓ Chunk ingestion complete (1 chunk with {len(nodes)} nodes, {len(relationships)} relationships)"
        )

    def clear_collection(self):
        """Delete and recreate the collection."""
        print(f"\n🗑️  Clearing Qdrant collection '{self.collection_name}'...")
        try:
            self.client.delete_collection(self.collection_name)
            print(f"  ✓ Deleted collection '{self.collection_name}'")
        except Exception as e:
            if "Not found" in str(e) or "does not exist" in str(e):
                print(f"  Collection '{self.collection_name}' doesn't exist")
            else:
                print(f"  Error deleting collection: {e}")

        # Recreate collection
        self._ensure_collection()
        print("✓ Qdrant collection cleared and recreated")

    def close(self):
        """Close the Qdrant client connection."""
        print("✓ Qdrant client closed")


def create_qdrant_client(
    collection_name: str = "neo4j_graph_embeddings",
) -> QdrantVectorClient:
    """
    Create Qdrant client from environment variables.

    Args:
        collection_name: Name of the collection to use

    Returns:
        Configured QdrantVectorClient instance
    """
    return QdrantVectorClient(collection_name=collection_name)
