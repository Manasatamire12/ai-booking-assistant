import numpy as np
from openai import OpenAI
from config.config import OPENAI_API_KEY

# OpenAI embedding model name – uses smaller, cheap embedding model
EMBEDDING_MODEL = "text-embedding-3-small"

_client = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=OPENAI_API_KEY)
    return _client


def embed_texts(texts):
    """
    texts: list of strings
    returns: np.ndarray of shape (len(texts), dim)
    Uses OpenAI embeddings so we don't depend on HuggingFace.
    """
    client = get_client()
    resp = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    vectors = [item.embedding for item in resp.data]
    return np.array(vectors, dtype="float32")