from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Medication
from app.schemas import MedicationCreate, MedicationOut
from typing import List
from app.services.openfda import fetch_medication_from_openfda, get_drug_info, get_drug_info_v2
router = APIRouter()

@router.post("/", response_model=MedicationOut)
def create_medication(med: MedicationCreate, db: Session = Depends(get_db)):
    new_med = Medication(**med.model_dump())
    db.add(new_med)
    db.commit()
    db.refresh(new_med)
    return new_med

@router.get("/", response_model=List[MedicationOut])
def get_medications(db: Session = Depends(get_db)):
    meds = db.query(Medication).all()
    return meds

# Search for medications using external OpenFDA API
@router.get("/drug-search")
async def adverse_search(drug: str):
    return await get_drug_info(drug)


@router.get("/adverse-search")
async def adverse_search(drug: str):
    return await fetch_medication_from_openfda(drug)


