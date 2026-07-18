from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum


class RetrievalMethod(str, Enum):
    no_rag = "no_rag"
    vector_rag = "vector_rag"
    graph_rag = "graph_rag"


class UserOut(BaseModel):
    id: str
    email: str
    name: Optional[str] = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class EmailOut(BaseModel):
    id: str
    gmail_message_id: str
    thread_id: Optional[str] = None
    sender: str
    sender_name: Optional[str] = None
    subject: Optional[str] = None
    snippet: Optional[str] = None
    received_at: Optional[datetime] = None
    category: str
    priority_score: float
    is_spam: bool
    is_archived: bool
    summary: Optional[str] = None
    action_items: Optional[str] = None

    class Config:
        from_attributes = True


class SyncRequest(BaseModel):
    max_results: int = 50


class SummarizeRequest(BaseModel):
    email_id: str
    retrieval_method: RetrievalMethod = RetrievalMethod.vector_rag


class DigestRequest(BaseModel):
    retrieval_method: RetrievalMethod = RetrievalMethod.vector_rag
    max_emails: int = 30


class DigestOut(BaseModel):
    id: str
    digest_date: datetime
    content: str
    retrieval_method: str
    email_count: int

    class Config:
        from_attributes = True


class ReplyRequest(BaseModel):
    email_id: str
    tone: str = "professional"
    retrieval_method: RetrievalMethod = RetrievalMethod.vector_rag


class ReplyOut(BaseModel):
    suggestions: List[str]


class ReminderRequest(BaseModel):
    email_id: str
    remind_at: datetime
    note: Optional[str] = None


class ReminderOut(BaseModel):
    id: str
    email_id: str
    remind_at: datetime
    note: Optional[str] = None
    is_completed: bool

    class Config:
        from_attributes = True


class RagCompareRequest(BaseModel):
    query: str
    top_k: int = 5


class RagResult(BaseModel):
    method: str
    retrieved_email_ids: List[str]
    latency_ms: float
    answer: str


class RagCompareOut(BaseModel):
    query: str
    results: List[RagResult]


class PreferenceUpdate(BaseModel):
    default_retrieval_method: Optional[RetrievalMethod] = None
    spam_auto_archive: Optional[bool] = None
    digest_hour: Optional[int] = None


class PreferenceOut(BaseModel):
    default_retrieval_method: str
    spam_auto_archive: bool
    digest_hour: int

    class Config:
        from_attributes = True
