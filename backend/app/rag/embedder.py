import abc
import hashlib
import re
import unicodedata
from typing import List, Optional
import httpx
import numpy as np

from app.config import settings


def strip_vietnamese_accents(text: str) -> str:
    """
    Converts Vietnamese accented text into lowercase ASCII-folded form
    so both accented ('Yêu cầu chức năng') and unaccented ('yeu cau chuc nang')
    queries align cleanly in hybrid search.
    """
    if not text:
        return ""
    folded = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", folded)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch)).lower()


class BaseEmbeddingService(abc.ABC):
    @abc.abstractmethod
    def embed_documents(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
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
    "mỗi", "một", "hai", "ba", "bốn", "năm", "cả", "lại", "đã", "sẽ", "đang",
    "la", "cua", "va", "cac", "nhung", "duoc", "voi", "ve", "gom", "gi", "nao",
    "nhu", "the", "tai", "nay", "do", "mot", "bon", "nam", "da", "se",
}


class LocalDeterministicEmbeddingService(BaseEmbeddingService):
    """
    High-performance deterministic embedding service combining accented tokens,
    accent-folded Vietnamese tokens, and subword 3-grams with L2 cosine normalization.
    """
    def __init__(self, dim: int = 384):
        self._dim = dim

    @property
    def dimension(self) -> int:
        return self._dim

    def _embed_single_vec(self, text: str) -> np.ndarray:
        vec = np.zeros(self._dim, dtype=np.float32)
        if not text:
            return vec

        cleaned = text.lower().strip()
        raw_tokens = [t for t in re.findall(r"\w+", cleaned) if t not in STOPWORDS]
        folded_tokens = [
            t for t in re.findall(r"\w+", strip_vietnamese_accents(cleaned))
            if t not in STOPWORDS
        ]
        if not raw_tokens and not folded_tokens:
            return vec

        for token in raw_tokens:
            h = int(hashlib.md5(token.encode("utf-8")).hexdigest()[:8], 16) % self._dim
            vec[h] += 1.0
            for i in range(len(token) - 2):
                gram = token[i : i + 3]
                hg = int(hashlib.sha256(gram.encode("utf-8")).hexdigest()[:8], 16) % self._dim
                vec[hg] += 0.30

        # Accent-folded Vietnamese bridge for typo/unaccented resilience
        for ftok in folded_tokens:
            hf = int(hashlib.md5(f"vi:{ftok}".encode("utf-8")).hexdigest()[:8], 16) % self._dim
            vec[hf] += 0.65

        norm = np.linalg.norm(vec)
        if norm > 1e-9:
            vec = vec / norm
        return vec

    def _embed_single(self, text: str) -> List[float]:
        return self._embed_single_vec(text).tolist()

    def embed_documents(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        return [self._embed_single(t) for t in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed_single(text)


class OpenAIEmbeddingService(BaseEmbeddingService):
    def __init__(self, api_key: str, model: str = "text-embedding-3-small", base_url: Optional[str] = None):
        self.api_key = api_key
        self.model = model
        raw_base = (base_url or settings.OPENAI_BASE_URL or "https://api.openai.com/v1").strip().rstrip("/")
        raw_base = re.sub(r"/chat/completions$", "", raw_base)
        self.embeddings_url = raw_base if raw_base.endswith("/embeddings") else f"{raw_base}/embeddings"
        self._dim = 1536

    @property
    def dimension(self) -> int:
        return self._dim

    def embed_documents(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        if not texts:
            return []
        all_embeddings: List[List[float]] = []
        step = max(1, batch_size)
        url = self.embeddings_url
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        with httpx.Client(timeout=30.0) as client:
            for i in range(0, len(texts), step):
                batch = texts[i : i + step]
                res = client.post(url, headers=headers, json={"input": batch, "model": self.model})
                if res.status_code != 200:
                    raise RuntimeError(f"OpenAI embeddings API returned HTTP {res.status_code}")
                data = sorted(res.json().get("data", []), key=lambda x: x.get("index", 0))
                all_embeddings.extend([item["embedding"] for item in data])
        return all_embeddings

    def embed_query(self, text: str) -> List[float]:
        return self.embed_documents([text], batch_size=1)[0]


def get_embedding_service() -> BaseEmbeddingService:
    provider = (settings.EMBEDDING_PROVIDER or "local").strip().lower()
    if provider == "openai":
        if settings.OPENAI_API_KEY:
            return OpenAIEmbeddingService(api_key=settings.OPENAI_API_KEY)
        return LocalDeterministicEmbeddingService()
    if provider == "local":
        return LocalDeterministicEmbeddingService()
    raise ValueError(
        f"Unsupported EMBEDDING_PROVIDER: '{settings.EMBEDDING_PROVIDER}'. Supported: 'local', 'openai'."
    )
