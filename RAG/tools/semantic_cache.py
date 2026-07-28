"""
semantic_cache.py
-----------------
In-memory semantic cache using embedding cosine similarity.
"""

import asyncio
import numpy as np
from typing import Optional, Any, Dict, List

class SemanticCache:
    """
    A semantic cache that stores question-response pairs.
    Uses cosine similarity of embeddings to find similar questions.
    """
    def __init__(self, embeddings_model, threshold: float = 0.85):
        self.embeddings_model = embeddings_model
        self.threshold = threshold
        self.cache: List[Dict[str, Any]] = []
        self._lock = asyncio.Lock()

    def _cosine_similarity(self, v1: np.ndarray, v2: np.ndarray) -> float:
        """Calculates cosine similarity between two vectors."""
        norm1 = np.linalg.norm(v1)
        norm2 = np.linalg.norm(v2)
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return np.dot(v1, v2) / (norm1 * norm2)

    async def get(self, question: str) -> Optional[Dict[str, Any]]:
        """
        Searches for a semantically similar question in the cache.
        Returns the cached response if similarity >= threshold.
        """
        if not self.cache:
            return None

        print(f"--- Cache Lookup: '{question}' ---")
        q_emb = await self.embeddings_model.aembed_query(question)
        q_vec = np.array(q_emb)

        best_match = None
        max_sim = -1.0

        async with self._lock:
            for item in self.cache:
                sim = self._cosine_similarity(q_vec, item['embedding'])
                if sim > max_sim:
                    max_sim = sim
                    best_match = item

        if max_sim >= self.threshold:
            print(f"--- Cache HIT: Similarity {max_sim:.4f} with '{best_match['question']}' ---")
            return best_match['response']

        print(f"--- Cache MISS: Max similarity {max_sim:.4f} ---")
        return None

    async def set(self, question: str, response: Dict[str, Any]):
        """Stores a question and its response in the cache."""
        # Check if already in cache (optional, but good for cleanliness)
        q_emb = await self.embeddings_model.aembed_query(question)
        async with self._lock:
            self.cache.append({
                'question': question,
                'embedding': np.array(q_emb),
                'response': response
            })
        print(f"--- Cached: '{question}' ---")
