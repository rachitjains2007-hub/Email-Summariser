import re

URGENT_KEYWORDS = ["urgent", "asap", "immediately", "deadline", "action required", "important"]
MEETING_KEYWORDS = ["meeting", "calendar", "invite", "schedule", "zoom", "call"]
FINANCE_KEYWORDS = ["invoice", "payment", "receipt", "bill", "subscription", "refund"]
NEWSLETTER_KEYWORDS = ["unsubscribe", "newsletter", "digest", "weekly update"]
SOCIAL_KEYWORDS = ["liked your", "commented", "followed you", "friend request"]

CATEGORY_KEYWORDS = {
    "urgent": URGENT_KEYWORDS,
    "meetings": MEETING_KEYWORDS,
    "finance": FINANCE_KEYWORDS,
    "newsletters": NEWSLETTER_KEYWORDS,
    "social": SOCIAL_KEYWORDS,
}


def categorize_email(subject: str, body: str, sender: str) -> str:
    text = f"{subject} {body}".lower()

    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in text for keyword in keywords):
            return category

    if re.search(r"noreply|no-reply|notifications@", sender.lower()):
        return "notifications"

    return "general"


def compute_priority_score(subject: str, body: str, sender: str, category: str) -> float:
    text = f"{subject} {body}".lower()
    score = 0.3

    if category == "urgent":
        score += 0.4
    elif category == "meetings":
        score += 0.25
    elif category == "finance":
        score += 0.15
    elif category in ("newsletters", "social", "notifications"):
        score -= 0.2

    if any(keyword in text for keyword in URGENT_KEYWORDS):
        score += 0.2

    if "?" in text:
        score += 0.05

    if re.search(r"noreply|no-reply", sender.lower()):
        score -= 0.15

    return max(0.0, min(1.0, round(score, 2)))
