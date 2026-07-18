from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from datetime import datetime
from app.database import get_db
from app.auth.oauth import get_authorization_url, exchange_code_for_tokens
from app.auth.dependencies import create_access_token, get_current_user
from app.models.orm_models import User, UserPreference
from app.schemas import UserOut
from app.config import get_settings
from googleapiclient.discovery import build

router = APIRouter(prefix="/auth", tags=["auth"])
settings = get_settings()


@router.get("/login")
def login():
    return {"authorization_url": get_authorization_url()}


@router.get("/callback")
def callback(code: str, db: Session = Depends(get_db)):
    credentials = exchange_code_for_tokens(code)

    oauth2_service = build("oauth2", "v2", credentials=credentials)
    user_info = oauth2_service.userinfo().get().execute()

    email = user_info.get("email")
    name = user_info.get("name")

    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(email=email, name=name)
        db.add(user)
        db.flush()
        db.add(UserPreference(user_id=user.id))

    user.google_access_token = credentials.token
    user.google_refresh_token = credentials.refresh_token or user.google_refresh_token
    user.token_expiry = credentials.expiry
    user.name = name
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id)
    redirect_url = f"{settings.frontend_url}/dashboard?token={token}"
    return RedirectResponse(redirect_url)


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
