from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
from app.database import SessionLocal
from app.models.orm_models import User, ScheduledReminder

scheduler = BackgroundScheduler()


def check_due_reminders():
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        due_reminders = (
            db.query(ScheduledReminder)
            .filter(ScheduledReminder.is_completed == False, ScheduledReminder.remind_at <= now)
            .all()
        )
        for reminder in due_reminders:
            reminder.is_completed = True
            db.add(reminder)
        db.commit()
    finally:
        db.close()


def start_scheduler():
    if not scheduler.running:
        scheduler.add_job(check_due_reminders, "interval", minutes=5, id="reminder_check", replace_existing=True)
        scheduler.start()


def shutdown_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
