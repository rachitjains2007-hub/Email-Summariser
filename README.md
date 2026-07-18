# Email Summarizer — GraphRAG vs Vector RAG

An email summarization and prioritization system that processes Gmail inboxes,
categorizes and scores messages, generates daily digests, drafts replies, and
schedules reminders — with a choice of three retrieval strategies (No RAG,
Vector RAG, GraphRAG) that can be compared side by side.

## Structure

```
email-summarizer/
  backend/     FastAPI app (Python)
  frontend/    Next.js app (React)
```

## Backend

```
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in your keys
uvicorn app.main:app --reload
```

Required `.env` values:
- `GEMINI_API_KEY` — used for summarization, digest generation, and reply drafting (free tier key from aistudio.google.com)
- `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` — OAuth credentials from Google Cloud Console
  (enable the Gmail API, add `http://localhost:8000/auth/callback` as an authorized redirect URI)
- `JWT_SECRET` — any random string for signing session tokens

### Key backend modules

- `app/gmail/` — Gmail API client and message parsing
- `app/rag/` — the three retrievers (`no_rag.py`, `vector_rag.py`, `graph_rag.py`),
  a shared interface (`base.py`), embeddings (`embeddings.py`), and a comparator
  that runs all three and times them (`comparator.py`)
- `app/services/` — summarization (Gemini API), categorization, spam detection,
  reply generation, and the reminder scheduler
- `app/routers/` — REST endpoints grouped by feature

## Frontend

```
cd frontend
npm install
cp .env.local.example .env.local   # if you need a non-default API URL
npm run dev
```

Set `NEXT_PUBLIC_API_URL` if the backend isn't on `http://localhost:8000`.

### Key frontend pieces

- `components/RetrievalSelector.jsx` — the No RAG / Vector RAG / GraphRAG picker,
  used when summarizing an email, drafting a reply, or generating a digest
- `components/RagComparisonView.jsx` — runs a query against all three retrievers
  at once and shows retrieved emails, latency, and generated answer side by side
- `components/EmailList.jsx`, `EmailCard.jsx`, `SummaryPanel.jsx` — inbox browsing,
  summarization, replies, and reminders
- `context/AuthContext.js` — session handling after the Google OAuth redirect

## How the three retrieval methods differ

| Method | Approach |
|---|---|
| No RAG | Uses only the most recent emails, no scoring |
| Vector RAG | Embeds every email and ranks by cosine similarity to the query |
| GraphRAG | Builds a graph linking emails by sender, thread, and shared keywords, then ranks by personalized PageRank from query-matched nodes |

The comparison view calls `/rag/compare`, which runs all three against the same
query and returns retrieved email IDs, latency, and a generated answer for each.
