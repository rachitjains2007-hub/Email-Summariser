import base64
import re
from datetime import datetime
from email.utils import parseaddr, parsedate_to_datetime


def decode_body_part(data: str) -> str:
    if not data:
        return ""
    padded = data + "=" * (-len(data) % 4)
    try:
        return base64.urlsafe_b64decode(padded).decode("utf-8", errors="ignore")
    except Exception:
        return ""


def strip_html(text: str) -> str:
    text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<script[^>]*>.*?</script>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_body(payload: dict) -> str:
    if not payload:
        return ""

    if payload.get("mimeType") == "text/plain" and payload.get("body", {}).get("data"):
        return decode_body_part(payload["body"]["data"])

    if payload.get("mimeType") == "text/html" and payload.get("body", {}).get("data"):
        return strip_html(decode_body_part(payload["body"]["data"]))

    parts = payload.get("parts", [])
    plain_candidates = []
    html_candidates = []

    for part in parts:
        mime = part.get("mimeType", "")
        if mime == "text/plain" and part.get("body", {}).get("data"):
            plain_candidates.append(decode_body_part(part["body"]["data"]))
        elif mime == "text/html" and part.get("body", {}).get("data"):
            html_candidates.append(strip_html(decode_body_part(part["body"]["data"])))
        elif "parts" in part:
            nested = extract_body(part)
            if nested:
                plain_candidates.append(nested)

    if plain_candidates:
        return "\n".join(plain_candidates)
    if html_candidates:
        return "\n".join(html_candidates)
    return ""


def get_header(headers: list, name: str) -> str:
    for header in headers:
        if header.get("name", "").lower() == name.lower():
            return header.get("value", "")
    return ""


def parse_gmail_message(raw_message: dict) -> dict:
    payload = raw_message.get("payload", {})
    headers = payload.get("headers", [])

    from_header = get_header(headers, "From")
    sender_name, sender_email = parseaddr(from_header)

    date_header = get_header(headers, "Date")
    try:
        received_at = parsedate_to_datetime(date_header) if date_header else None
    except Exception:
        received_at = None

    body = extract_body(payload)

    return {
        "gmail_message_id": raw_message.get("id"),
        "thread_id": raw_message.get("threadId"),
        "sender": sender_email or from_header,
        "sender_name": sender_name or None,
        "subject": get_header(headers, "Subject"),
        "snippet": raw_message.get("snippet", ""),
        "body": body[:8000],
        "received_at": received_at,
        "labels": raw_message.get("labelIds", []),
    }
