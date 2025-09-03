from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app import schemas, models
from sqlalchemy import select
from app.db import get_db
from app.models import User
from app.schemas import UserCreate, UserOut
from app.security import hash_password
from typing import List

router = APIRouter()

@router.post("/", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    # Uniqueness checks
    existing = db.execute(
        select(models.User).where(
            (models.User.username == payload.username) | (models.User.email == payload.email)
        )
    ).scalars().first()

    if existing:
        if existing.username == payload.username:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")
        if existing.email == payload.email:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already in use")

    # Hash password
    pwd_hash = hash_password(payload.password)

    # Create user row
    user = models.User(
        username=payload.username,
        email=payload.email,
        password_hash=pwd_hash,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return user

@router.get("/", response_model=List[UserOut])
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return users