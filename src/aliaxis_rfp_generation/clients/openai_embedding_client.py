"""OpenAI embedding client for entity resolution.

This module provides a specialized client for generating embeddings
using OpenAI's text-embedding-3-large model with caching and batch processing.
"""

import hashlib
import os
import pickle
from pathlib import Path

import numpy as np
from openai import OpenAI


class OpenAIEmbeddingClient:
    """Client for generating embeddings with OpenAI.

    This client provides:
    - Batch processing for efficiency
    - Caching to avoid redundant API calls
    - Cosine similarity computation
    - Support for text-embedding-3-large (3072 dimensions)
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str = "text-embedding-3-large",
        dimensions: int = 3072,
        cache_enabled: bool = True,
        cache_dir: str = ".cache/embeddings",
        max_retries: int = 3,
        timeout: int = 30,
    ):
        """Initialize OpenAI embedding client.

        Args:
            api_key: OpenAI API key (defaults to OPENAI_API_KEY env var)
            model: Embedding model name
            dimensions: Embedding vector dimensions
            cache_enabled: Enable caching
            cache_dir: Directory for cache storage
            max_retries: Maximum API retries
            timeout: API timeout in seconds
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key not provided")

        self.client = OpenAI(
            api_key=self.api_key, max_retries=max_retries, timeout=timeout
        )
        self.model = model
        self.dimensions = dimensions
        self.cache_enabled = cache_enabled
        self.cache_dir = Path(cache_dir)

        # Create cache directory if needed
        if self.cache_enabled:
            self.cache_dir.mkdir(parents=True, exist_ok=True)

        # Statistics
        self.cache_hits = 0
        self.cache_misses = 0
        self.api_calls = 0

    def generate_embedding(self, text: str) -> list[float]:
        """Generate embedding for text.

        Args:
            text: Input text

        Returns:
            Embedding vector (list of floats)
        """
        # Check cache first
        if self.cache_enabled:
            cached = self._get_from_cache(text)
            if cached is not None:
                self.cache_hits += 1
                return cached

        self.cache_misses += 1
        self.api_calls += 1

        # Generate embedding via API
        response = self.client.embeddings.create(input=text, model=self.model)
        embedding = response.data[0].embedding

        # Cache the result
        if self.cache_enabled:
            self._save_to_cache(text, embedding)

        return embedding

    def generate_batch_embeddings(
        self, texts: list[str], batch_size: int = 100
    ) -> list[list[float]]:
        """Generate embeddings in batches for efficiency.

        Args:
            texts: List of texts
            batch_size: Number of texts per API call

        Returns:
            List of embedding vectors
        """
        embeddings = []
        uncached_texts = []
        uncached_indices = []

        # Check cache for all texts
        if self.cache_enabled:
            for idx, text in enumerate(texts):
                cached = self._get_from_cache(text)
                if cached is not None:
                    embeddings.append((idx, cached))
                    self.cache_hits += 1
                else:
                    uncached_texts.append(text)
                    uncached_indices.append(idx)
                    self.cache_misses += 1
        else:
            uncached_texts = texts
            uncached_indices = list(range(len(texts)))

        # Generate embeddings for uncached texts in batches
        for i in range(0, len(uncached_texts), batch_size):
            batch = uncached_texts[i : i + batch_size]
            batch_indices = uncached_indices[i : i + batch_size]

            self.api_calls += 1
            response = self.client.embeddings.create(input=batch, model=self.model)

            batch_embeddings = [item.embedding for item in response.data]

            # Add to results and cache
            for idx, embedding in zip(batch_indices, batch_embeddings):
                embeddings.append((idx, embedding))
                if self.cache_enabled:
                    self._save_to_cache(uncached_texts[uncached_indices.index(idx)], embedding)

        # Sort by original index
        embeddings.sort(key=lambda x: x[0])
        return [emb for _, emb in embeddings]

    def cosine_similarity(
        self, embedding1: list[float], embedding2: list[float]
    ) -> float:
        """Calculate cosine similarity between embeddings.

        Args:
            embedding1: First embedding
            embedding2: Second embedding

        Returns:
            Similarity score (0-1)
        """
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)

        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot_product / (norm1 * norm2))

    def batch_cosine_similarity(
        self, query_embedding: list[float], embeddings: list[list[float]]
    ) -> list[float]:
        """Calculate cosine similarity between query and multiple embeddings.

        Args:
            query_embedding: Query embedding
            embeddings: List of embeddings to compare

        Returns:
            List of similarity scores
        """
        query_vec = np.array(query_embedding)
        embeddings_matrix = np.array(embeddings)

        # Normalize query
        query_norm = query_vec / np.linalg.norm(query_vec)

        # Normalize embeddings
        norms = np.linalg.norm(embeddings_matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1  # Avoid division by zero
        embeddings_norm = embeddings_matrix / norms

        # Compute similarities
        similarities = np.dot(embeddings_norm, query_norm)

        return similarities.tolist()

    def _get_cache_key(self, text: str) -> str:
        """Generate cache key for text.

        Args:
            text: Input text

        Returns:
            MD5 hash of text
        """
        return hashlib.md5(text.encode()).hexdigest()

    def _get_from_cache(self, text: str) -> list[float] | None:
        """Retrieve embedding from cache.

        Args:
            text: Input text

        Returns:
            Cached embedding or None
        """
        cache_key = self._get_cache_key(text)
        cache_file = self.cache_dir / f"{cache_key}.pkl"

        if cache_file.exists():
            try:
                with open(cache_file, "rb") as f:
                    return pickle.load(f)
            except Exception:
                # If cache is corrupted, return None
                return None

        return None

    def _save_to_cache(self, text: str, embedding: list[float]) -> None:
        """Save embedding to cache.

        Args:
            text: Input text
            embedding: Embedding vector
        """
        cache_key = self._get_cache_key(text)
        cache_file = self.cache_dir / f"{cache_key}.pkl"

        try:
            with open(cache_file, "wb") as f:
                pickle.dump(embedding, f)
        except Exception:
            # Silently fail if caching fails
            pass

    def clear_cache(self) -> None:
        """Clear all cached embeddings."""
        if self.cache_dir.exists():
            for cache_file in self.cache_dir.glob("*.pkl"):
                cache_file.unlink()

    def get_cache_stats(self) -> dict[str, int | float]:
        """Get cache statistics.

        Returns:
            Dictionary with cache statistics
        """
        total_requests = self.cache_hits + self.cache_misses
        hit_rate = (
            (self.cache_hits / total_requests * 100) if total_requests > 0 else 0.0
        )

        return {
            "cache_hits": self.cache_hits,
            "cache_misses": self.cache_misses,
            "total_requests": total_requests,
            "hit_rate_percent": hit_rate,
            "api_calls": self.api_calls,
        }

    def reset_stats(self) -> None:
        """Reset cache statistics."""
        self.cache_hits = 0
        self.cache_misses = 0
        self.api_calls = 0


def create_embedding_client(
    api_key: str | None = None,
    model: str = "text-embedding-3-large",
    cache_enabled: bool = True,
) -> OpenAIEmbeddingClient:
    """Create OpenAI embedding client with default settings.

    Args:
        api_key: OpenAI API key
        model: Embedding model
        cache_enabled: Enable caching

    Returns:
        Configured OpenAIEmbeddingClient instance
    """
    return OpenAIEmbeddingClient(
        api_key=api_key, model=model, cache_enabled=cache_enabled
    )

