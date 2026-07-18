from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from datetime import datetime, timedelta
from app.config import get_settings

settings = get_settings()


class GmailClient:
    def __init__(self, access_token: str, refresh_token: str, token_expiry: datetime = None):
        self.credentials = Credentials(
            token=access_token,
            refresh_token=refresh_token,
            token_uri="https://oauth2.googleapis.com/token",
            client_id=settings.google_client_id,
            client_secret=settings.google_client_secret,
        )
        if token_expiry and token_expiry < datetime.utcnow():
            self.credentials.refresh(Request())
        self.service = build("gmail", "v1", credentials=self.credentials)

    def get_updated_tokens(self):
        return {
            "access_token": self.credentials.token,
            "refresh_token": self.credentials.refresh_token,
            "expiry": self.credentials.expiry,
        }

    def list_messages(self, max_results: int = 50, query: str = ""):
        response = self.service.users().messages().list(
            userId="me", maxResults=max_results, q=query
        ).execute()
        return response.get("messages", [])

    def get_message(self, message_id: str):
        return self.service.users().messages().get(
            userId="me", id=message_id, format="full"
        ).execute()

    def get_user_profile(self):
        return self.service.users().getProfile(userId="me").execute()

    def archive_message(self, message_id: str):
        return self.service.users().messages().modify(
            userId="me", id=message_id, body={"removeLabelIds": ["INBOX"]}
        ).execute()

    def trash_message(self, message_id: str):
        return self.service.users().messages().trash(userId="me", id=message_id).execute()
