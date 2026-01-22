import numpy as np
from typing import List, Tuple
from pypdf import PdfReader

from models.embeddings import embed_texts
from config.config import CHUNK_SIZE, CHUNK_OVERLAP, TOP_K


def _chunk_text(text: str) -> List[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunks.append(text[start:end])
        start = end - CHUNK_OVERLAP
    return chunks


class SimpleVectorStore:
    """
    Very simple in‑memory vector store using NumPy.
    Good enough for this assignment and avoids faiss.
    """

    def __init__(self):
        self.texts: List[str] = []
        self.embeddings: np.ndarray | None = None

    def build_from_texts(self, texts: List[str]):
        self.texts = texts
        if not texts:
            self.embeddings = None
            return
        self.embeddings = embed_texts(texts)

    def search(self, query: str, k: int = TOP_K) -> List[Tuple[str, float]]:
        if self.embeddings is None or not self.texts:
            return []
        q_emb = embed_texts([query])[0]  # shape (dim,)
        # cosine similarity
        norms = np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(q_emb)
        sims = (self.embeddings @ q_emb) / (norms + 1e-8)
        # get top k indices
        idxs = np.argsort(-sims)[:k]
        results = []
        for idx in idxs:
            results.append((self.texts[int(idx)], float(sims[int(idx)])))
        return results


def pdfs_to_chunks(file_list) -> List[str]:
    all_chunks: List[str] = []
    for file in file_list:
        reader = PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        chunks = _chunk_text(text)
        all_chunks.extend(chunks)
    return all_chunks
