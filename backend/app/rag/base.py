from abc import ABC, abstractmethod
from typing import List
from sqlalchemy.orm import Session


class RetrievalResult:
    def __init__(self, email_id: str, content: str, score: float, reason: str = ""):
        self.email_id = email_id
        self.content = content
        self.score = score
        self.reason = reason


class BaseRetriever(ABC):
    name = "base"

    def __init__(self, db: Session, user_id: str):
        self.db = db
        self.user_id = user_id

    @abstractmethod
    def retrieve(self, query: str, top_k: int = 5) -> List[RetrievalResult]:
        raise NotImplementedError

    def build_context(self, results: List[RetrievalResult]) -> str:
        if not results:
            return ""
        blocks = []
        for r in results:
            blocks.append(f"[{r.email_id}] (score={r.score:.3f}) {r.content}")
        return "\n\n".join(blocks)
