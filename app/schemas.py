from pydantic import BaseModel, EmailStr, Field
from typing import List

class MedicationCreate(BaseModel):
    name: str
    dosage: str
    route: str
    side_effects: List[str]

class MedicationOut(MedicationCreate):
    id: int

    class Config:
        orm_mode = True

class UserCreate(BaseModel):
    username: str = Field(min_length=6, max_length=20, pattern=r"^[a-zA-Z0-9]+$")
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr

    class Config:
        from_attributes = True  # Pydantic v2 (use orm_mode=True on v1)