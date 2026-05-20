legalmindai

## Backend (FastAPI)

The `backend/` directory contains a production-ready FastAPI backend that powers the LegalMind AI landing page and future app:

- JWT authentication
- PostgreSQL + pgvector for vector search
- Pinecone + OpenAI-powered RAG pipeline
- VAPI webhook integration for voice calls
- Document upload and indexing
- Case search, appointments, and analytics

### Local Development

1. Create `backend/.env` (or export env vars) based on `backend/.env.example`.
2. Start services with Docker:

```bash
docker-compose up --build
```

3. FastAPI will be available at `http://localhost:8000` with docs at `http://localhost:8000/docs`.

### Core API Endpoints

- `GET /api/health` – Health check
- `POST /api/auth/token` – Obtain JWT token
- `POST /api/demo/query` – Demo handler for landing page
- `POST /api/vapi/webhook` – VAPI call webhook
- `POST /api/rag/search` – RAG-based legal search
- `POST /api/documents/upload` – Upload legal documents
- `GET /api/cases/search` – Search Supreme Court cases
- `POST /api/appointments/book` – Book consultations
- `GET /api/analytics/stats` – Landing page stats

### VAPI Voice Receptionist (AttorneyAI)

The backend includes a full VAPI.ai integration for an AttorneyAI voice receptionist:

- Assistant config: `backend/app/config/vapi_assistant_config.json`
- Webhook endpoint: `POST /api/vapi/webhook`
- Tooling implementation: `backend/app/services/vapi.py`
- VAPI client: `backend/app/services/vapi_service.py`

**Required environment variables (backend/.env):**

- `VAPI_API_KEY` – VAPI API key
- `VAPI_WEBHOOK_SECRET` – HMAC secret for verifying webhook signatures
- `VAPI_BASE_URL` – VAPI API base URL (default `https://api.vapi.ai`)
- `VAPI_ASSISTANT_ID` – Optional; set after first assistant creation
- `N8N_WEBHOOK_URL` – Optional; n8n workflow URL for call events
- `DASHBOARD_STREAM_URL` – Optional; real-time dashboard endpoint
- `ENCRYPTION_KEY` – Optional Fernet key for encrypting transcripts/PII

**Testing VAPI tools locally:**

```bash
cd backend
python -m scripts.test_vapi
```

This script simulates the main conversation functions (`search_practice_areas`, `check_lawyer_availability`,
`book_consultation`, `qualify_case`, `search_knowledge_base`). Ensure the database and RAG dependencies are running.
