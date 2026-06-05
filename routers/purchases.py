from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import as_buy_transactions, as_buy_detail_transactions
from datetime import datetime

router = APIRouter(prefix="/purchases", tags=["Purchases"])

@router.get("/")
def get_all_purchases(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    purchases = db.query(as_buy_transactions).offset(skip).limit(limit).all()
    return purchases

@router.get("/{invoice_id}")
def get_purchase_detail(invoice_id: str, db: Session = Depends(get_db)):
    purchase = db.query(as_buy_transactions).filter(as_buy_transactions.invoiceBuyID == invoice_id).first()
    if not purchase:
        raise HTTPException(status_code=404, detail="Purchase not found")
    
    details = db.query(as_buy_detail_transactions).filter(
        as_buy_detail_transactions.invoiceBuyID == invoice_id
    ).all()
    
    return {
        "purchase": purchase,
        "details": details
    }
