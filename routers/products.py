from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from crud import get_products, get_product_by_barcode, create_product
from schemas import ProductCreate, ProductResponse

router = APIRouter(prefix="/products", tags=["Products"])

@router.get("/", response_model=list[ProductResponse])
def read_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    products = get_products(db, skip=skip, limit=limit)
    return products

@router.get("/{barcode}", response_model=ProductResponse)
def read_product(barcode: str, db: Session = Depends(get_db)):
    product = get_product_by_barcode(db, barcode)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@router.post("/", response_model=ProductResponse)
def create_new_product(product: ProductCreate, db: Session = Depends(get_db)):
    existing = get_product_by_barcode(db, product.productBarcode)
    if existing:
        raise HTTPException(status_code=400, detail="Product barcode already exists")
    return create_product(db, product)
