# app/routes/auth.py
from datetime import datetime, timedelta, timezone
import os
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, update
from app.db import get_db
from app import models
from app.email_secure import generate_email_token, verify_email_token
from app.emailer import send_email, verification_email_html

router = APIRouter()

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
APP_BASE_URL = os.getenv("APP_BASE_URL", "http://localhost:3000")
RESEND_MIN_INTERVAL = int(os.getenv("RESEND_MIN_INTERVAL", "60"))  # seconds

def _verification_link(token: str) -> str:
    # You can land on frontend then call backend, or hit backend directly.
    # Option A: Frontend route that calls backend:
    #   return f"{APP_BASE_URL}/verify-email?token={token}"
    # Option B: Direct backend verification (simpler):
    return f"{API_BASE_URL}/auth/verify?token={token}"

@router.post("/auth/send-verification", status_code=status.HTTP_204_NO_CONTENT)
def send_verification_email(user_id: int, background: BackgroundTasks, db: Session = Depends(get_db)):
    user = db.execute(select(models.User).where(models.User.id == user_id)).scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.is_email_verified:
        raise HTTPException(status_code=400, detail="Email already verified")

    # Throttle resends: don’t resend too frequently
    if user.email_verification_sent_at:
        delta = datetime.now(timezone.utc) - user.email_verification_sent_at
        if delta < timedelta(seconds=RESEND_MIN_INTERVAL):
            raise HTTPException(status_code=429, detail="Please wait before requesting another email")

    token = generate_email_token(user.id, user.email)
    link = _verification_link(token)

    # Update last sent timestamp
    db.execute(
        update(models.User)
        .where(models.User.id == user.id)
        .values(email_verification_sent_at=datetime.now(timezone.utc))
    )
    db.commit()

    # Send asynchronously
    html = verification_email_html(link)
    background.add_task(send_email, user.email, "Verify your email", html)
    return

@router.get("/auth/verify", status_code=status.HTTP_200_OK)
def verify_email(token: str = Query(...), db: Session = Depends(get_db)):
    try:
        data = verify_email_token(token)  # {uid, email}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    user = db.execute(select(models.User).where(models.User.id == data["uid"])).scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.email.lower() != data["email"].lower():
        raise HTTPException(status_code=400, detail="Token/email mismatch")

    if user.is_email_verified:
        return {"detail": "Email already verified"}

    db.execute(
        update(models.User)
        .where(models.User.id == user.id)
        .values(is_email_verified=True)
    )
    db.commit()
    return {"detail": "Email verified successfully"}

@router.post("/auth/resend", status_code=status.HTTP_204_NO_CONTENT)
def resend_verification(email: str, background: BackgroundTasks, db: Session = Depends(get_db)):
    user = db.execute(select(models.User).where(models.User.email == email)).scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if user.is_email_verified:
        raise HTTPException(status_code=400, detail="Email already verified")

    # Throttle resends
    if user.email_verification_sent_at:
        delta = datetime.now(timezone.utc) - user.email_verification_sent_at
        if delta < timedelta(seconds=RESEND_MIN_INTERVAL):
            raise HTTPException(status_code=429, detail="Please wait before requesting another email")

    token = generate_email_token(user.id, user.email)
    link = _verification_link(token)

    db.execute(
        update(models.User)
        .where(models.User.id == user.id)
        .values(email_verification_sent_at=datetime.now(timezone.utc))
    )
    db.commit()

    html = verification_email_html(link)
    background.add_task(send_email, user.email, "Verify your email", html)
    return
