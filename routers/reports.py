from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from crud import get_daily_report, get_top_products
from datetime import date

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/daily/{report_date}")
def daily_report(report_date: date, db: Session = Depends(get_db)):
    return get_daily_report(db, report_date)

@router.get("/top-products")
def top_products(limit: int = 10, db: Session = Depends(get_db)):
    return get_top_products(db, limit)
