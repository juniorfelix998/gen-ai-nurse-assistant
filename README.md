# AI Nutrition & Fitness Assistant

Local AI-powered nutrition and fitness coach using **Gemma-4-E2B-it** via Ollama.

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- [Ollama](https://ollama.com) installed

### 1. Pull the model (once)
```bash
ollama pull gemma4:e2b
```

### 2. Start Ollama
```bash
OLLAMA_ORIGINS="*" ollama serve
```

### 3. Start the backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 4. Start the frontend
```bash
cd frontend
npm install
npm run dev
```

### 5. Open the app
```
http://localhost:5173
```

---

## Health Check
```bash
curl http://localhost:8000/health
```
Expected (with Ollama running):
```json
{ "status": "ok", "ollama_reachable": true, "ollama_model": "gemma4:e2b" }
```

## Project Structure
```
nutrition-assistant/
├── backend/
│   ├── app/
│   │   ├── main.py       ← FastAPI app + routes
│   │   ├── config.py     ← Settings (pydantic-settings)
│   │   ├── schemas.py    ← Pydantic models
│   │   └── ollama.py     ← Ollama async client
│   ├── requirements.txt
│   └── .env
└── frontend/
    ├── src/
    │   ├── App.jsx       ← Phase 1: health check UI
    │   └── main.jsx
    └── vite.config.js    ← Proxy → backend:8000
```

## Development Phases

| Phase | Status | Description |
|-------|--------|-------------|
| 1 | ✅ | Infrastructure: FastAPI + Schemas + Ollama client + React |
| 2 | ✅ | AI pipeline: system prompt + RAG + /generate endpoint |
| 3 | ✅ | Frontend: chat UI + meal/workout cards |
| 4 | ✅ | Evaluation + demo polish |
