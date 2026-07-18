from google import genai
from app.config import get_settings

settings = get_settings()
_client = None

# Updated model
MODEL_NAME = "gemini-3.5-flash"


def get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.gemini_api_key)
    return _client


def summarize_email(subject: str, body: str) -> dict:
    prompt = f"""Summarize this email in 2-3 concise sentences and extract action items.

Subject: {subject}

Body:
{body[:4000]}

Respond exactly in this format:

SUMMARY: <summary>

ACTION_ITEMS: <comma separated action items or "none">
"""

    response = get_client().models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    text = response.text or ""

    summary = ""
    action_items = ""

    for line in text.splitlines():
        if line.startswith("SUMMARY:"):
            summary = line.replace("SUMMARY:", "").strip()

        elif line.startswith("ACTION_ITEMS:"):
            action_items = line.replace("ACTION_ITEMS:", "").strip()

    return {
        "summary": summary if summary else text,
        "action_items": action_items,
    }


def generate_daily_digest(email_summaries: list) -> str:
    joined = "\n".join(
        f"- [{item['category']}] {item['subject']}: {item['summary']}"
        for item in email_summaries
    )

    prompt = f"""
Create a daily digest from these processed emails.

{joined}

Group by category and keep it under 300 words.
"""

    response = get_client().models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text or ""


def generate_answer_from_context(query: str, context: str):

    if not context:
        return "No relevant emails found."

    prompt = f"""
Using ONLY the context below answer the question.

Context:
{context}

Question:
{query}
"""

    response = get_client().models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return response.text or ""