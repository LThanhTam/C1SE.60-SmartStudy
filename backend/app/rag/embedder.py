import abc
import hashlib
import math
import re
from typing import List
import numpy as np

from app.config import settings


class BaseEmbeddingService(abc.ABC):
    @abc.abstractmethod
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        pass

    @abc.abstractmethod
    def embed_query(self, text: str) -> List[float]:
        pass

    @property
    @abc.abstractmethod
    def dimension(self) -> int:
        pass


STOPWORDS = {
    "là", "của", "và", "các", "những", "cho", "trong", "được", "với", "khi",
    "về", "gồm", "gì", "nào", "như", "thế", "theo", "tại", "ở", "này", "đó",
    "the", "of", "and", "is", "in", "to", "a", "an", "for", "with", "on",
    "tính", "tiếp", "tương", "ra", "sao", "bao", "nhiêu", "ai", "cách",
    "mỗi", "một", "hai", "ba", "bốn", "năm", "cả", "lại", "đã", "sẽ", "đang"
}


class LocalDeterministicEmbeddingService(BaseEmbeddingService):
    """
    High-performance, deterministic embedding service based on character/word n-gram hashing
    and L2 cosine normalization with stopword attenuation.
    """
    def __init__(self, dim: int = 384):
        self._dim = dim

    @property
    def dimension(self) -> int:
        return self._dim

    def _embed_single(self, text: str) -> List[float]:
        vec = np.zeros(self._dim, dtype=np.float32)
        if not text:
            return vec.tolist()

        cleaned = text.lower().strip()
        tokens = [t for t in re.findall(r"\w+", cleaned) if t not in STOPWORDS]
        if not tokens:
            return vec.tolist()

        for token in tokens:
            h = int(hashlib.md5(token.encode("utf-8")).hexdigest()[:8], 16) % self._dim
            vec[h] += 1.0

            # Subword 3-grams for stem similarity
            for i in range(len(token) - 2):
                gram = token[i:i+3]
                hg = int(hashlib.sha256(gram.encode("utf-8")).hexdigest()[:8], 16) % self._dim
                vec[hg] += 0.35

        # L2 normalize
        norm = np.linalg.norm(vec)
        if norm > 1e-9:
            vec = vec / norm
        return vec.tolist()

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._embed_single(t) for t in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed_single(text)


class OpenAIEmbeddingService(BaseEmbeddingService):
    def __init__(self, api_key: str, model: str = "text-embedding-3-small"):
        self.api_key = api_key
        self.model = model
        from openai import OpenAI
        self.client = OpenAI(api_key=api_key)
        self._dim = 1536

    @property
    def dimension(self) -> int:
        return self._dim

    def embed_documents(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        if not texts:
            return []
        all_embeddings: List[List[float]] = []
        step = max(1, batch_size)
        for i in range(0, len(texts), step):
            batch = texts[i : i + step]
            res = self.client.embeddings.create(input=batch, model=self.model)
            all_embeddings.extend([item.embedding for item in res.data])
        return all_embeddings

    def embed_query(self, text: str) -> List[float]:
        res = self.client.embeddings.create(input=[text], model=self.model)
        return res.data[0].embedding


def get_embedding_service() -> BaseEmbeddingService:
    provider = settings.EMBEDDING_PROVIDER.lower()
    if provider == "openai" and settings.OPENAI_API_KEY:
        try:
            return OpenAIEmbeddingService(api_key=settings.OPENAI_API_KEY)
        except Exception:
            pass
    return LocalDeterministicEmbeddingService()
