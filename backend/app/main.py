from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db
from app.config import get_settings
from app.routers import auth_router, emails_router, summary_router, rag_router
from app.services.scheduler import start_scheduler, shutdown_scheduler

settings = get_settings()

app = FastAPI(title="Email Summarizer API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(emails_router.router)
app.include_router(summary_router.router)
app.include_router(rag_router.router)


@app.on_event("startup")
def on_startup():
    init_db()
    start_scheduler()


@app.on_event("shutdown")
def on_shutdown():
    shutdown_scheduler()


@app.get("/health")
def health_check():
    return {"status": "ok"}
