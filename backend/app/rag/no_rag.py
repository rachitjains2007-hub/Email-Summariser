from typing import List
from app.rag.base import BaseRetriever, RetrievalResult
from app.models.orm_models import Email


class NoRagRetriever(BaseRetriever):
    name = "no_rag"

    def retrieve(self, query: str, top_k: int = 5) -> List[RetrievalResult]:
        emails = (
            self.db.query(Email)
            .filter(Email.user_id == self.user_id)
            .order_by(Email.received_at.desc())
            .limit(top_k)
            .all()
        )
        results = []
        for email in emails:
            content = f"From: {email.sender_name or email.sender} | Subject: {email.subject} | {email.snippet or ''}"
            results.append(RetrievalResult(email_id=email.id, content=content, score=0.0, reason="most recent, no retrieval scoring"))
        return results
