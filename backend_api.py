import hashlib
import io
import json
import os
import sqlite3
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone
from typing import Optional

import qrcode
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

app = FastAPI(title="Pi-Trust Shield API")

DB_PATH = os.getenv("DEALS_DB_PATH", "deals.db")
PI_API_BASE = "https://api.minepi.com/v2"

SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "").strip()
USE_SUPABASE = bool(SUPABASE_URL and SUPABASE_KEY)

ALLOWED_TRANSITIONS = {
    "DRAFT": {"LOCKED_TERMS"},
    "LOCKED_TERMS": {"DELIVERY_SUBMITTED", "DISPUTE"},
    "DELIVERY_SUBMITTED": {"COMPLETED", "DISPUTE"},
    "COMPLETED": set(),
    "DISPUTE": set(),
}


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS deals (
                deal_id TEXT PRIMARY KEY,
                data TEXT NOT NULL
            )
            """
        )
        conn.commit()


def _supabase_request(method: str, path: str, payload: Optional[dict] = None, extra_headers: Optional[dict] = None):
    url = f"{SUPABASE_URL}/rest/v1/{path}"
    headers = {
        "apikey": SUPABASE_KEY,
        "Content-Type": "application/json",
    }
    if SUPABASE_KEY.startswith("eyJ"):
        headers["Authorization"] = f"Bearer {SUPABASE_KEY}"
    if extra_headers:
        headers.update(extra_headers)
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        print(f"SUPABASE_HTTP_ERROR {e.code}: {err_body}", flush=True)
        raise HTTPException(status_code=502, detail=f"Supabase error ({e.code}): {err_body}")
    except Exception as e:
        print(f"SUPABASE_CONN_ERROR: {str(e)}", flush=True)
        raise HTTPException(status_code=502, detail=f"Supabase connection error: {str(e)}")


def save_deal(deal: dict):
    if USE_SUPABASE:
        _supabase_request(
            "POST",
            "deals?on_conflict=deal_id",
            payload={
                "deal_id": deal["deal_id"],
                "data": deal,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            },
            extra_headers={"Prefer": "resolution=merge-duplicates,return=minimal"},
        )
        return

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO deals (deal_id, data) VALUES (?, ?)",
            (deal["deal_id"], json.dumps(deal, ensure_ascii=False)),
        )
        conn.commit()


def load_deal(deal_id: str) -> Optional[dict]:
    if USE_SUPABASE:
        q_id = urllib.parse.quote(deal_id, safe="")
        rows = _supabase_request("GET", f"deals?deal_id=eq.{q_id}&select=data&limit=1")
        if rows and isinstance(rows, list):
            return rows[0].get("data")
        return None

    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute(
            "SELECT data FROM deals WHERE deal_id = ?", (deal_id,)
        ).fetchone()
    return json.loads(row[0]) if row else None


if not USE_SUPABASE:
    init_db()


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


class ApprovePaymentRequest(BaseModel):
    payment_id: str


class CompletePaymentRequest(BaseModel):
    payment_id: str
    txid: str


def call_pi_api(path: str, payload: Optional[dict] = None) -> dict:
    api_key = os.getenv("PI_STAGING_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(status_code=500, detail="PI_STAGING_API_KEY is not configured on Render")

    url = f"{PI_API_BASE}{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else b""
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "Authorization": f"Key {api_key}",
            "Content-Type": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {"ok": True}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        raise HTTPException(status_code=502, detail=f"Pi API error ({e.code}): {err_body}")
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Pi API connection error: {str(e)}")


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


@app.api_route("/health", methods=["GET", "HEAD"])
def health():
    return {
        "status": "ok",
        "network": "Staging (Testnet)",
        "api_key_configured": bool(os.getenv("PI_STAGING_API_KEY")),
        "storage": "supabase" if USE_SUPABASE else "sqlite",
    }


@app.post("/api/payments/approve")
def approve_payment(req: ApprovePaymentRequest):
    return call_pi_api(f"/payments/{req.payment_id}/approve")


@app.post("/api/payments/complete")
def complete_payment(req: CompletePaymentRequest):
    return call_pi_api(f"/payments/{req.payment_id}/complete", {"txid": req.txid})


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
    save_deal(deal)
    return deal


@app.get("/api/deals/{deal_id}")
def get_deal(deal_id: str):
    deal = load_deal(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    return deal


@app.post("/api/deals/{deal_id}/transition")
def transition_deal(deal_id: str, req: TransitionRequest):
    deal = load_deal(deal_id)
    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")
    current = deal["status"]
    if req.next_status not in ALLOWED_TRANSITIONS[current]:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid transition: {current} -> {req.next_status}",
        )
    deal["status"] = req.next_status
    if req.pi_payment_id:
        deal["pi_payment_id"] = req.pi_payment_id
    deal["events"].append({
        "status": req.next_status,
        "at": datetime.now(timezone.utc).isoformat(),
        "note": req.note or "",
    })
    save_deal(deal)
    return deal


@app.get("/api/deals/{deal_id}/qr.png")
def deal_qr(deal_id: str):
    deal = load_deal(deal_id)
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
