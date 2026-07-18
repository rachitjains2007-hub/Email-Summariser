from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import get_current_user
from app.models.orm_models import User, Email, DailyDigest
from app.schemas import SummarizeRequest, DigestRequest, DigestOut
from app.services.summarizer import summarize_email, generate_daily_digest

router = APIRouter(prefix="/summary", tags=["summary"])


@router.post("/email")
def summarize_single_email(request: SummarizeRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    email_record = db.query(Email).filter(Email.id == request.email_id, Email.user_id == current_user.id).first()
    if not email_record:
        raise HTTPException(status_code=404, detail="Email not found")

    result = summarize_email(email_record.subject or "", email_record.body or email_record.snippet or "")
    email_record.summary = result["summary"]
    email_record.action_items = result["action_items"]
    email_record.is_processed = True
    db.commit()

    return {"summary": email_record.summary, "action_items": email_record.action_items}


@router.post("/digest", response_model=DigestOut)
def create_daily_digest(request: DigestRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    emails = (
        db.query(Email)
        .filter(Email.user_id == current_user.id, Email.is_spam == False, Email.is_archived == False)
        .order_by(Email.priority_score.desc())
        .limit(request.max_emails)
        .all()
    )

    if not emails:
        raise HTTPException(status_code=400, detail="No emails available to digest")

    summaries = []
    for email_record in emails:
        if not email_record.summary:
            result = summarize_email(email_record.subject or "", email_record.body or email_record.snippet or "")
            email_record.summary = result["summary"]
            email_record.action_items = result["action_items"]
            email_record.is_processed = True
        summaries.append({
            "subject": email_record.subject or "(no subject)",
            "summary": email_record.summary,
            "category": email_record.category,
        })

    digest_content = generate_daily_digest(summaries)

    digest = DailyDigest(
        user_id=current_user.id,
        content=digest_content,
        retrieval_method=request.retrieval_method.value,
        email_count=len(emails),
    )
    db.add(digest)
    db.commit()
    db.refresh(digest)

    return digest


@router.get("/digest/latest", response_model=DigestOut)
def get_latest_digest(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    digest = (
        db.query(DailyDigest)
        .filter(DailyDigest.user_id == current_user.id)
        .order_by(DailyDigest.digest_date.desc())
        .first()
    )
    if not digest:
        raise HTTPException(status_code=404, detail="No digest found")
    return digest
