from __future__ import annotations

import os
from datetime import datetime
from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel, Field


class PaymentRequest(BaseModel):
    amount: float = Field(..., gt=0, description="Payment amount in the source currency")
    currency: str = Field(..., min_length=3, max_length=3, description="ISO currency code")
    destination_country: str = Field(
        ..., min_length=2, max_length=2, description="ISO country code of the beneficiary"
    )
    corridor: Optional[str] = Field(None, description="Logical corridor name, e.g. EU-UK")
    reference: Optional[str] = Field(None, description="Human readable reference for the transfer")


class PaymentResponse(BaseModel):
    id: str
    status: str
    received_at: datetime
    amount: float
    currency: str
    destination_country: str
    corridor: Optional[str] = None
    reference: Optional[str] = None


app = FastAPI(title="Payment Orchestrator", version="0.1.0")


@app.get("/health")
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "apim_gateway_url": os.getenv("APIM_GATEWAY_URL", "unset"),
        "oidc_issuer": os.getenv("OIDC_ISSUER", "unset"),
    }


@app.post("/payments/international", response_model=PaymentResponse)
def create_payment(request: PaymentRequest) -> PaymentResponse:
    now = datetime.utcnow()
    payment_id = f"pay-{int(now.timestamp())}"
    return PaymentResponse(
        id=payment_id,
        status="received",
        received_at=now,
        amount=request.amount,
        currency=request.currency.upper(),
        destination_country=request.destination_country.upper(),
        corridor=request.corridor,
        reference=request.reference,
    )
