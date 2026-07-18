import re

SPAM_PHRASES = [
    "you won", "claim your prize", "click here now", "free money",
    "act now", "limited time offer", "risk free", "100% free",
    "congratulations you", "verify your account immediately",
    "wire transfer", "nigerian prince", "work from home earn",
]

SUSPICIOUS_TLDS = [".ru", ".xyz", ".top", ".click", ".gq", ".tk"]


def is_spam(subject: str, body: str, sender: str) -> bool:
    text = f"{subject} {body}".lower()
    sender_lower = sender.lower()

    phrase_hits = sum(1 for phrase in SPAM_PHRASES if phrase in text)
    if phrase_hits >= 2:
        return True

    if any(sender_lower.endswith(tld) for tld in SUSPICIOUS_TLDS):
        return True

    exclamation_ratio = text.count("!") / max(len(text.split()), 1)
    if exclamation_ratio > 0.15:
        return True

    caps_words = re.findall(r"\b[A-Z]{4,}\b", f"{subject} {body}")
    if len(caps_words) > 6:
        return True

    if phrase_hits == 1 and ("http" in text or "www." in text):
        return True

    return False
