from sqlalchemy import Column, String, Text, Boolean, DateTime, ForeignKey, Float, Integer
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from app.database import Base


def gen_id():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=gen_id)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=True)
    google_access_token = Column(Text, nullable=True)
    google_refresh_token = Column(Text, nullable=True)
    token_expiry = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    emails = relationship("Email", back_populates="owner", cascade="all, delete-orphan")
    preferences = relationship("UserPreference", back_populates="owner", uselist=False, cascade="all, delete-orphan")


class Email(Base):
    __tablename__ = "emails"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"))
    gmail_message_id = Column(String, index=True, nullable=False)
    thread_id = Column(String, index=True, nullable=True)
    sender = Column(String, nullable=False)
    sender_name = Column(String, nullable=True)
    subject = Column(String, nullable=True)
    snippet = Column(Text, nullable=True)
    body = Column(Text, nullable=True)
    received_at = Column(DateTime, nullable=True)
    category = Column(String, default="uncategorized")
    priority_score = Column(Float, default=0.0)
    is_spam = Column(Boolean, default=False)
    is_archived = Column(Boolean, default=False)
    is_processed = Column(Boolean, default=False)
    summary = Column(Text, nullable=True)
    action_items = Column(Text, nullable=True)
    embedding = Column(Text, nullable=True)

    owner = relationship("User", back_populates="emails")


class DailyDigest(Base):
    __tablename__ = "daily_digests"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"))
    digest_date = Column(DateTime, default=datetime.utcnow)
    content = Column(Text, nullable=False)
    retrieval_method = Column(String, default="vector_rag")
    email_count = Column(Integer, default=0)


class ScheduledReminder(Base):
    __tablename__ = "scheduled_reminders"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"))
    email_id = Column(String, ForeignKey("emails.id"))
    remind_at = Column(DateTime, nullable=False)
    note = Column(String, nullable=True)
    is_completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id = Column(String, primary_key=True, default=gen_id)
    user_id = Column(String, ForeignKey("users.id"), unique=True)
    default_retrieval_method = Column(String, default="vector_rag")
    spam_auto_archive = Column(Boolean, default=True)
    digest_hour = Column(Integer, default=8)

    owner = relationship("User", back_populates="preferences")
