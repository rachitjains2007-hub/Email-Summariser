from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.dependencies import get_current_user
from app.models.orm_models import User, Email, ScheduledReminder, UserPreference
from app.schemas import RagCompareRequest, RagCompareOut, ReplyRequest, ReplyOut, ReminderRequest, ReminderOut, PreferenceUpdate, PreferenceOut
from app.rag.comparator import compare_all_methods, run_retrieval
from app.services.reply_generator import generate_reply_suggestions

router = APIRouter(tags=["rag"])


@router.post("/rag/compare", response_model=RagCompareOut)
def compare_retrieval_methods(request: RagCompareRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    results = compare_all_methods(db, current_user.id, request.query, request.top_k)
    return {"query": request.query, "results": results}


@router.post("/rag/query")
def query_single_method(request: RagCompareRequest, method: str = "vector_rag", db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return run_retrieval(method, db, current_user.id, request.query, request.top_k)


@router.post("/replies/generate", response_model=ReplyOut)
def generate_replies(request: ReplyRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    email_record = db.query(Email).filter(Email.id == request.email_id, Email.user_id == current_user.id).first()
    if not email_record:
        raise HTTPException(status_code=404, detail="Email not found")

    suggestions = generate_reply_suggestions(
        db, current_user.id, email_record.subject or "", email_record.body or email_record.snippet or "",
        request.tone, request.retrieval_method.value,
    )
    return {"suggestions": suggestions}


@router.post("/reminders", response_model=ReminderOut)
def create_reminder(request: ReminderRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    email_record = db.query(Email).filter(Email.id == request.email_id, Email.user_id == current_user.id).first()
    if not email_record:
        raise HTTPException(status_code=404, detail="Email not found")

    reminder = ScheduledReminder(
        user_id=current_user.id,
        email_id=request.email_id,
        remind_at=request.remind_at,
        note=request.note,
    )
    db.add(reminder)
    db.commit()
    db.refresh(reminder)
    return reminder


@router.get("/reminders")
def list_reminders(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return db.query(ScheduledReminder).filter(ScheduledReminder.user_id == current_user.id).all()


@router.get("/preferences", response_model=PreferenceOut)
def get_preferences(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    prefs = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not prefs:
        prefs = UserPreference(user_id=current_user.id)
        db.add(prefs)
        db.commit()
        db.refresh(prefs)
    return prefs


@router.put("/preferences", response_model=PreferenceOut)
def update_preferences(request: PreferenceUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    prefs = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not prefs:
        prefs = UserPreference(user_id=current_user.id)
        db.add(prefs)

    if request.default_retrieval_method is not None:
        prefs.default_retrieval_method = request.default_retrieval_method.value
    if request.spam_auto_archive is not None:
        prefs.spam_auto_archive = request.spam_auto_archive
    if request.digest_hour is not None:
        prefs.digest_hour = request.digest_hour

    db.commit()
    db.refresh(prefs)
    return prefs
