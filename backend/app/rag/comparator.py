import time
from typing import List
from sqlalchemy.orm import Session
from app.rag.no_rag import NoRagRetriever
from app.rag.vector_rag import VectorRagRetriever
from app.rag.graph_rag import GraphRagRetriever
from app.rag.base import BaseRetriever, RetrievalResult
from app.services.summarizer import generate_answer_from_context

RETRIEVER_REGISTRY = {
    "no_rag": NoRagRetriever,
    "vector_rag": VectorRagRetriever,
    "graph_rag": GraphRagRetriever,
}


def get_retriever(method: str, db: Session, user_id: str) -> BaseRetriever:
    retriever_cls = RETRIEVER_REGISTRY.get(method, VectorRagRetriever)
    return retriever_cls(db, user_id)


def run_retrieval(method: str, db: Session, user_id: str, query: str, top_k: int = 5):
    retriever = get_retriever(method, db, user_id)
    start = time.perf_counter()
    results: List[RetrievalResult] = retriever.retrieve(query, top_k=top_k)
    latency_ms = (time.perf_counter() - start) * 1000
    context = retriever.build_context(results)
    answer = generate_answer_from_context(query, context)
    return {
        "method": method,
        "retrieved_email_ids": [r.email_id for r in results],
        "latency_ms": round(latency_ms, 2),
        "answer": answer,
    }


def compare_all_methods(db: Session, user_id: str, query: str, top_k: int = 5):
    return [run_retrieval(method, db, user_id, query, top_k) for method in RETRIEVER_REGISTRY.keys()]
