from sqlalchemy.orm import Session
from app.services.summarizer import get_client
from app.rag.comparator import get_retriever


def generate_reply_suggestions(db: Session, user_id: str, email_subject: str, email_body: str, tone: str, retrieval_method: str) -> list:
    retriever = get_retriever(retrieval_method, db, user_id)
    query = f"{email_subject} {email_body[:300]}"
    related = retriever.retrieve(query, top_k=3)
    context = retriever.build_context(related)

    prompt = f"""Draft 3 distinct short reply options to this email in a {tone} tone.
Use the related email context only if genuinely relevant.

Original email subject: {email_subject}
Original email body: {email_body[:2000]}

Related context:
{context or "none"}

Respond with each reply option separated by a line containing only ---"""

    response = get_client().models.generate_content(
    model="gemini-3.5-flash",
    contents=prompt
)
    text = response.text or ""
    suggestions = [chunk.strip() for chunk in text.split("---") if chunk.strip()]
    return suggestions[:3]
