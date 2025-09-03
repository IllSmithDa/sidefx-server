from sqlalchemy import Column, Integer, String, UniqueConstraint, DateTime, func, Boolean
from datetime import datetime, timezone
from sqlalchemy.dialects.postgresql import ARRAY
from app.db import Base

class Medication(Base):
    __tablename__ = "medications"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    dosage = Column(String)
    route = Column(String)
    side_effects = Column(ARRAY(String))


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        UniqueConstraint("username", name="uq_users_username"),
        UniqueConstraint("email", name="uq_users_email"),
    )

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), nullable=False, index=True)
    email = Column(String(255), nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    is_email_verified = Column(Boolean, nullable=False, server_default="false")
    email_verification_sent_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)