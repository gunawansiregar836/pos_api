from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from crud import create_sale, get_sales, get_sale_by_invoice
from schemas import SaleCreate, SaleResponse

router = APIRouter(prefix="/sales", tags=["Sales"])

@router.post("/")
def create_new_sale(sale: SaleCreate, db: Session = Depends(get_db)):
    try:
        result = create_sale(db, sale)
        return {
            "message": "Sale successful",
            "invoiceID": result.invoiceID,
            "total": result.trxTotal,
            "change": result.trxChange
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/")
def read_sales(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return get_sales(db, skip=skip, limit=limit)

@router.get("/{invoice_id}")
def read_sale_detail(invoice_id: str, db: Session = Depends(get_db)):
    result = get_sale_by_invoice(db, invoice_id)
    if not result:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return result
