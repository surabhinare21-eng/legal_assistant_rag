import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List
import os

_model = None
_faiss_index = None
_chunk_store = []   

def get_model():
    global _model
    if _model is None:
        model_name = os.getenv("EMBEDDING_MODEL", "all-mpnet-base-v2")
        _model = SentenceTransformer(model_name)
    return _model

def embed_texts(texts: List[str]) -> np.ndarray:
    """Return float32 numpy array of shape (N, 768)."""
    model = get_model()
    embeddings = model.encode(texts, batch_size=32,
                              show_progress_bar=False,
                              normalize_embeddings=True)
    return embeddings.astype(np.float32)

def build_faiss_index(embeddings: np.ndarray) -> faiss.Index:
    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)   
    index.add(embeddings)
    return index

def search_faiss(query: str, index: faiss.Index,
                 chunks: List[dict], top_k=5) -> List[dict]:
    q_emb = embed_texts([query])
    scores, ids = index.search(q_emb, top_k)
    results = []
    for score, idx in zip(scores[0], ids[0]):
        if idx != -1:
            results.append({**chunks[idx], "score": float(score)})
    return results
