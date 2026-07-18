from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.auth.dependencies import get_current_user
from app.models.orm_models import User, Email
from app.schemas import EmailOut, SyncRequest
from app.gmail.client import GmailClient
from app.gmail.parser import parse_gmail_message
from app.services.categorizer import categorize_email, compute_priority_score
from app.services.spam_filter import is_spam

router = APIRouter(prefix="/emails", tags=["emails"])


@router.post("/sync")
def sync_emails(request: SyncRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not current_user.google_access_token:
        raise HTTPException(status_code=400, detail="Google account not connected")

    client = GmailClient(
        current_user.google_access_token,
        current_user.google_refresh_token,
        current_user.token_expiry,
    )

    updated_tokens = client.get_updated_tokens()
    if updated_tokens["access_token"] != current_user.google_access_token:
        current_user.google_access_token = updated_tokens["access_token"]
        db.add(current_user)
        db.commit()

    message_refs = client.list_messages(max_results=request.max_results)
    synced_count = 0

    for ref in message_refs:
        existing = db.query(Email).filter(
            Email.user_id == current_user.id,
            Email.gmail_message_id == ref["id"],
        ).first()
        if existing:
            continue

        raw_message = client.get_message(ref["id"])
        parsed = parse_gmail_message(raw_message)

        category = categorize_email(parsed["subject"] or "", parsed["body"] or "", parsed["sender"] or "")
        spam_flag = is_spam(parsed["subject"] or "", parsed["body"] or "", parsed["sender"] or "")
        priority = compute_priority_score(parsed["subject"] or "", parsed["body"] or "", parsed["sender"] or "", category)

        email_record = Email(
            user_id=current_user.id,
            gmail_message_id=parsed["gmail_message_id"],
            thread_id=parsed["thread_id"],
            sender=parsed["sender"],
            sender_name=parsed["sender_name"],
            subject=parsed["subject"],
            snippet=parsed["snippet"],
            body=parsed["body"],
            received_at=parsed["received_at"],
            category=category,
            priority_score=priority,
            is_spam=spam_flag,
        )
        db.add(email_record)
        synced_count += 1

    db.commit()
    return {"synced": synced_count, "total_fetched": len(message_refs)}


@router.get("", response_model=List[EmailOut])
def list_emails(
    category: Optional[str] = None,
    include_spam: bool = False,
    include_archived: bool = False,
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Email).filter(Email.user_id == current_user.id)

    if category:
        query = query.filter(Email.category == category)
    if not include_spam:
        query = query.filter(Email.is_spam == False)
    if not include_archived:
        query = query.filter(Email.is_archived == False)

    return query.order_by(Email.priority_score.desc()).limit(limit).all()


@router.post("/{email_id}/archive")
def archive_email(email_id: str, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    email_record = db.query(Email).filter(Email.id == email_id, Email.user_id == current_user.id).first()
    if not email_record:
        raise HTTPException(status_code=404, detail="Email not found")

    email_record.is_archived = True
    db.commit()

    try:
        client = GmailClient(current_user.google_access_token, current_user.google_refresh_token, current_user.token_expiry)
        client.archive_message(email_record.gmail_message_id)
    except Exception:
        pass

    return {"status": "archived"}


@router.post("/spam/archive-all")
def archive_all_spam(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    spam_emails = db.query(Email).filter(
        Email.user_id == current_user.id,
        Email.is_spam == True,
        Email.is_archived == False,
    ).all()

    client = None
    try:
        client = GmailClient(current_user.google_access_token, current_user.google_refresh_token, current_user.token_expiry)
    except Exception:
        pass

    for email_record in spam_emails:
        email_record.is_archived = True
        if client:
            try:
                client.archive_message(email_record.gmail_message_id)
            except Exception:
                pass

    db.commit()
    return {"archived_count": len(spam_emails)}
