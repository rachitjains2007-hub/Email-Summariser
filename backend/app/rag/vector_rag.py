from typing import List
from app.rag.base import BaseRetriever, RetrievalResult
from app.rag.embeddings import embed_text, deserialize_embedding, cosine_similarity, serialize_embedding
from app.models.orm_models import Email
import numpy as np


class VectorRagRetriever(BaseRetriever):
    name = "vector_rag"

    def _ensure_embedding(self, email: Email) -> np.ndarray:
        if email.embedding:
            return deserialize_embedding(email.embedding)
        text = f"{email.subject or ''} {email.snippet or ''} {email.body or ''}"
        vector = embed_text(text)
        email.embedding = serialize_embedding(vector)
        self.db.add(email)
        return np.array(vector, dtype=np.float32)

    def retrieve(self, query: str, top_k: int = 5) -> List[RetrievalResult]:
        emails = self.db.query(Email).filter(Email.user_id == self.user_id).all()
        if not emails:
            return []

        query_vector = np.array(embed_text(query), dtype=np.float32)
        scored = []
        for email in emails:
            email_vector = self._ensure_embedding(email)
            score = cosine_similarity(query_vector, email_vector)
            scored.append((score, email))

        self.db.commit()
        scored.sort(key=lambda pair: pair[0], reverse=True)

        results = []
        for score, email in scored[:top_k]:
            content = f"From: {email.sender_name or email.sender} | Subject: {email.subject} | {email.snippet or ''}"
            results.append(RetrievalResult(email_id=email.id, content=content, score=score, reason="cosine similarity to query embedding"))
        return results
