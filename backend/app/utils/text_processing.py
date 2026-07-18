import re


def truncate(text: str, max_chars: int = 500) -> str:
    if not text:
        return ""
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rsplit(" ", 1)[0] + "..."


def clean_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def extract_email_domain(email_address: str) -> str:
    match = re.search(r"@([\w.-]+)", email_address or "")
    return match.group(1) if match else ""
