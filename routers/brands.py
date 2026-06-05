from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models import as_brands

router = APIRouter(prefix="/brands", tags=["Brands"])

@router.get("/")
def get_all_brands(db: Session = Depends(get_db)):
    brands = db.query(as_brands).filter(as_brands.brandStatus == 'Y').all()
    return brands
