# Vehicle Claims Agentic AI — Local Demo MVP

A runnable, Python-only UI demo for vehicle damage assessment and claims triage.

## What is included
- Streamlit UI for claim intake and evidence upload.
- FastAPI backend.
- LangGraph workflow with specialist nodes: damage, policy, fraud, estimate, and decision synthesis.
- SQLite persistence for local demo claims and assessment results.
- Human-review status for uncertain/high-impact cases.
- Optional Azure OpenAI adapter point; default mode is deterministic synthetic demo output.

> Important: The included assessment outputs are **simulated demo results**, not real computer-vision, fraud, coverage, or repair decisions. Do not use this MVP to settle, reject, or pay real claims.

## Requirements
- Python 3.10+
- pip

## Run locally

### 1. Create environment and install
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Start API
```bash
uvicorn backend.main:app --reload --port 8000
```
API docs: http://localhost:8000/docs

### 3. Start Streamlit UI (new terminal)
```bash
streamlit run frontend/app.py
```

The UI calls `http://localhost:8000` by default. Override with:
```bash
API_BASE_URL=http://localhost:8000 streamlit run frontend/app.py
```

## Demo flow
1. Enter claimant, vehicle and incident details.
2. Upload sample vehicle images (the MVP stores files locally).
3. Submit the claim.
4. Watch the LangGraph workflow run.
5. Review damage, policy, fraud and repair estimate outputs.
6. Approve or request more information in the human-review panel.

## Configuration
Copy `.env.example` to `.env` and set values as required.
- `DATABASE_URL=sqlite:///./data/claims.db`
- `UPLOAD_DIR=./data/uploads`
- `ASSESSMENT_MODE=demo`
- `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_DEPLOYMENT` are placeholders for a future LLM integration.

## Architecture notes
- The demo workflow is intentionally bounded and deterministic.
- Financial calculations are Python code, not LLM-generated arithmetic.
- Policy eligibility is represented as a demo rule result, not a legal coverage determination.
- Fraud indicators are signals for review, not proof.
- Human approval is required before changing a claim to an approved state.
- For production, add authentication/authorization, tenant isolation, malware scanning, signed object-storage uploads, encryption, secrets management, migrations, robust observability, model evaluation, and audited state transitions.
