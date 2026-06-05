from fastapi import APIRouter, Depends1
from sqlalchemy.orm import Session
from database import get_db
from models import as_categories
from datetime import datetime

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.get("/")
def get_all_categories(db: Session = Depends(get_db)):
    categories = db.query(as_categories).filter(as_categories.categoryStatus == 'Y').all()
    return categories
