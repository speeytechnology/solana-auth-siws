from __future__ import annotations

import os
import secrets
import time
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from solders.pubkey import Pubkey
from solders.signature import Signature

app = FastAPI(
    title="Speey SIWS API",
    description="Sign-In with Solana — verify wallet signatures and issue session tokens.",
    version="0.1.0",
)

SESSION_TTL_SEC = int(os.environ.get("SESSION_TTL_SEC", "86400"))
_sessions: dict[str, dict[str, Any]] = {}


class VerifyRequest(BaseModel):
    public_key: str = Field(..., description="Base58 Solana address")
    message: str = Field(..., description="Exact UTF-8 message the wallet signed")
    signature: str = Field(..., description="Base58 ed25519 signature")


class VerifyResponse(BaseModel):
    session_token: str
    expires_at: int
    public_key: str


def _verify(public_key: str, message: str, signature: str) -> None:
    try:
        pubkey = Pubkey.from_string(public_key)
        sig = Signature.from_string(signature)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"invalid pubkey or signature: {exc}") from exc
    if not sig.verify(pubkey, message.encode("utf-8")):
        raise HTTPException(status_code=401, detail="signature verification failed")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/auth/verify", response_model=VerifyResponse)
def verify_sign_in(body: VerifyRequest) -> VerifyResponse:
    _verify(body.public_key, body.message, body.signature)
    token = secrets.token_urlsafe(32)
    expires_at = int(time.time()) + SESSION_TTL_SEC
    _sessions[token] = {"public_key": body.public_key, "expires_at": expires_at}
    return VerifyResponse(
        session_token=token,
        expires_at=expires_at,
        public_key=body.public_key,
    )


@app.get("/v1/auth/me")
def me(authorization: str | None = Header(default=None)) -> dict[str, str]:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing Bearer token")
    token = authorization.removeprefix("Bearer ").strip()
    row = _sessions.get(token)
    if not row or row["expires_at"] < time.time():
        raise HTTPException(status_code=401, detail="invalid or expired session")
    return {"public_key": row["public_key"]}