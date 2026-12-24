import hashlib
import io
import json
import os
import uuid
from datetime import datetime, timezone
from typing import Dict, Optional

import qrcode
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI(title="Pi-Trust Shield API")

ALLOWED_TRANSITIONS = {
    "DRAFT": {"LOCKED_TERMS"},
    "LOCKED_TERMS": {"DELIVERY_SUBMITTED", "DISPUTE"},
    "DELIVERY_SUBMITTED": {"COMPLETED", "DISPUTE"},
    "COMPLETED": set(),
    "DISPUTE": set(),
}

DEALS: Dict[str, dict] = {}


class CreateDealRequest(BaseModel):
    seller_pi_user: str
    buyer_pi_user: str
    item_title: str
    amount_pi_testnet: float
    delivery_terms: str


class TransitionRequest(BaseModel):
    next_status: str
    note: Optional[str] = ""
    pi_payment_id: Optional[str] = None


def canonical_payload(deal: dict) -> str:
    core = {
        "deal_id": deal["deal_id"],
        "seller_pi_user": deal["seller_pi_user"],
        "buyer_pi_user": deal["buyer_pi_user"],
        "item_title": deal["item_title"],
        "amount_pi_testnet": deal["amount_pi_testnet"],
        "delivery_terms": deal["delivery_terms"],
        "created_at": deal["created_at"],
    }
    return json.dumps(core, sort_keys=True, ensure_ascii=False)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "network": "Staging (Testnet)",
        "api_key_configured": bool(os.getenv("PI_STAGING_API_KEY")),
    }


@app.post("/api/deals")
def create_deal(req: CreateDealRequest):
    deal_id = f"PTS-{uuid.uuid4().hex[:8].upper()}"
    created_at = datetime.now(timezone.utc).isoformat()
    deal = {
        "deal_id": deal_id,
        "seller_pi_user": req.seller_pi_user.strip(),
        "buyer_pi_user": req.buyer_pi_user.strip(),
        "item_title": req.item_title.strip(),
        "amount_pi_testnet": round(float(req.amount_pi_testnet), 4),
        "delivery_terms": req.delivery_terms.strip(),
        "created_at": created_at,
        "status": "DRAFT",
        "pi_payment_id": None,
        "events": [{"status": "DRAFT", "at": created_at, "note": "Draft created"}],
    }
    deal["sha256_receipt"] = hashlib.sha256(canonical_payload(deal).encode("utf-8")).hexdigest()
    DEALS[deal_id] = deal
    return deal


@app.get("/api/deals/{deal_id}")
def get_deal(deal_id: str):
    deal = DEALS.get(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    return deal


@app.post("/api/deals/{deal_id}/transition")
def transition_deal(deal_id: str, req: TransitionRequest):
    deal = DEALS.get(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    current = deal["status"]
    if req.next_status not in ALLOWED_TRANSITIONS[current]:
        raise HTTPException(status_code=400, detail=f"Invalid transition: {current} -> {req.next_status}")
    deal["status"] = req.next_status
    if req.pi_payment_id:
        deal["pi_payment_id"] = req.pi_payment_id
    deal["events"].append({
        "status": req.next_status,
        "at": datetime.now(timezone.utc).isoformat(),
        "note": req.note or "",
    })
    return deal


@app.get("/api/deals/{deal_id}/qr.png")
def deal_qr(deal_id: str):
    deal = DEALS.get(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    payload = json.dumps({
        "deal_id": deal["deal_id"],
        "sha256": deal["sha256_receipt"],
        "status": deal["status"],
    })
    img = qrcode.make(payload)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")
