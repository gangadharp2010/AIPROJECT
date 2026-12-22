import uuid
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from backend.config import UPLOAD_DIR
from backend.database import init_db, save_claim, save_assessment, save_human_review, get_claim, list_claims
from backend.schemas import ClaimCreate, HumanDecision
from backend.agents import run_assessment

app = FastAPI(title="Vehicle Claims Agentic AI Demo API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"]
)

@app.on_event("startup")
def startup():
    init_db()

@app.get("/health")
def health():
    return {"status": "ok", "mode": "SIMULATED_DEMO"}

@app.post("/uploads")
async def upload_evidence(files: list[UploadFile] = File(...)):
    saved = []
    allowed = {".jpg", ".jpeg", ".png", ".webp"}
    for file in files:
        suffix = Path(file.filename or "").suffix.lower()
        if suffix not in allowed:
            raise HTTPException(400, f"Unsupported image type: {suffix}")
        content = await file.read()
        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(413, "Each image must be 10 MB or smaller.")
        name = f"{uuid.uuid4().hex}{suffix}"
        path = UPLOAD_DIR / name
        path.write_bytes(content)
        saved.append(str(path))
    return {"image_paths": saved}

@app.post("/claims")
def create_claim(payload: ClaimCreate):
    claim_id = f"CLM-{uuid.uuid4().hex[:10].upper()}"
    created_at = datetime.now(timezone.utc).isoformat()
    claim = payload.model_dump()
    save_claim(claim_id, created_at, claim)
    return {"id": claim_id, "created_at": created_at, "status": "SUBMITTED", "claim": claim}

@app.post("/claims/{claim_id}/assess")
def assess_claim(claim_id: str):
    record = get_claim(claim_id)
    if not record:
        raise HTTPException(404, "Claim not found")
    if record["assessment"]:
        return record
    assessment = run_assessment(record["claim"])
    save_assessment(claim_id, assessment, "PENDING_HUMAN_REVIEW")
    return get_claim(claim_id)

@app.get("/claims")
def claims():
    return list_claims()

@app.get("/claims/{claim_id}")
def claim_detail(claim_id: str):
    record = get_claim(claim_id)
    if not record:
        raise HTTPException(404, "Claim not found")
    return record

@app.post("/claims/{claim_id}/human-review")
def human_review(claim_id: str, payload: HumanDecision):
    record = get_claim(claim_id)
    if not record:
        raise HTTPException(404, "Claim not found")
    if not record["assessment"]:
        raise HTTPException(409, "Run assessment before human review")
    decision = payload.decision.upper()
    if decision not in {"APPROVE_FOR_NEXT_STAGE", "REQUEST_MORE_INFO", "ESCALATE"}:
        raise HTTPException(400, "Unsupported review decision")
    review = {
        "decision": decision,
        "reviewer": payload.reviewer,
        "notes": payload.notes,
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "note": "This records a demo workflow action only; no payment or claim rejection occurs."
    }
    status = {
        "APPROVE_FOR_NEXT_STAGE": "REVIEWED_NEXT_STAGE",
        "REQUEST_MORE_INFO": "MORE_INFO_REQUIRED",
        "ESCALATE": "ESCALATED"
    }[decision]
    save_human_review(claim_id, review, status)
    return get_claim(claim_id)
