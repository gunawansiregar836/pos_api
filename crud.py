from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from models import as_products, as_sales_transactions, as_sales_detail_transactions
from schemas import ProductCreate, SaleCreate
from datetime import date, datetime
import random
import string

def generate_invoice():
    """Generate invoice ID dengan panjang maksimal 16 karakter"""
    import random
    import string
    from datetime import datetime
    
    # 4 huruf acak + 12 digit datetime (YYMMDDHHMMSS) = 16 karakter
    random_part = ''.join(random.choices(string.ascii_uppercase, k=4))
    date_part = datetime.now().strftime('%y%m%d%H%M%S')  # 12 digit
    return f"{random_part}{date_part}"  # Total 16 karakter

# PRODUCT CRUD
def get_products(db: Session, skip: int = 0, limit: int = 100):
    return db.query(as_products).offset(skip).limit(limit).all()

def get_product_by_barcode(db: Session, barcode: str):
    return db.query(as_products).filter(as_products.productBarcode == barcode).first()

def create_product(db: Session, product: ProductCreate):
    db_product = as_products(**product.model_dump())
    db_product.createdDate = datetime.now()
    db_product.createdUserID = 1
    db_product.modifiedDate = datetime.now()
    db_product.modifiedUserID = 1
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product_stock(db: Session, barcode: str, qty: int, is_sale: bool = True):
    product = get_product_by_barcode(db, barcode)
    if product:
        if is_sale:
            product.productStock -= qty
        else:
            product.productStock += qty
        db.commit()
        db.refresh(product)
    return product

# SALE TRANSACTION
def create_sale(db: Session, sale: SaleCreate):
    invoice_id = generate_invoice()
    subtotal = sum(d.detailPrice * d.detailQty for d in sale.details)
    ppn = int(subtotal * 0.1)
    total = subtotal + ppn
    change = sale.trxPay - total
    
    # HITUNG TOTAL MODAL (HPP)
    total_modal = 0
    for item in sale.details:
        product = get_product_by_barcode(db, item.productBarcode)
        if product:
            total_modal += product.productBuyPrice * item.detailQty
    
    # Create main transaction
    db_sale = as_sales_transactions(
        invoiceID=invoice_id,
        memberID=sale.memberID or "",
        trxFullName=sale.trxFullName,
        trxAddress=sale.trxAddress,
        trxPhone=sale.trxPhone,
        trxDate=date.today(),
        trxTotalModal=total_modal,  # <-- ISI NILAI INI
        trxSubtotal=subtotal,
        trxDiscount=0,
        trxPPN=ppn,
        trxTotal=total,
        trxPay=sale.trxPay,
        trxChange=change if change > 0 else 0,
        trxStatus="1",
        createdDate=datetime.now(),
        createdUserID=1,
        modifiedDate=datetime.now(),
        modifiedUserID=1
    )
    db.add(db_sale)
    db.flush()
    
    # Create details & update stock
    for item in sale.details:
        product = get_product_by_barcode(db, item.productBarcode)
        detail_modal = product.productBuyPrice if product else 0
        
        db_detail = as_sales_detail_transactions(
    invoiceID=invoice_id,
    productBarcode=item.productBarcode,
    detailModal=detail_modal,
    detailSubtotalModal=detail_modal * item.detailQty,
    detailPrice=item.detailPrice,
    detailQty=item.detailQty,
    note="",  # <-- TAMBAHKAN INI
    discPercent=0,
    discTotal=0,
    detailSubtotal=item.detailPrice * item.detailQty,
    createdDate=datetime.now(),
    createdUserId=1,
    modifiedDate=datetime.now(),
    modifiedUserID=1
)
        db.add(db_detail)
        
        # Update stock
        update_product_stock(db, item.productBarcode, item.detailQty, is_sale=True)
    
    db.commit()
    db.refresh(db_sale)
    
    return db_sale

def get_sales(db: Session, skip: int = 0, limit: int = 100):
    return db.query(as_sales_transactions).order_by(desc(as_sales_transactions.trxDate)).offset(skip).limit(limit).all()

def get_sale_by_invoice(db: Session, invoice_id: str):
    sale = db.query(as_sales_transactions).filter(as_sales_transactions.invoiceID == invoice_id).first()
    if sale:
        details = db.query(as_sales_detail_transactions).filter(
            as_sales_detail_transactions.invoiceID == invoice_id
        ).all()
        return {"sale": sale, "details": details}
    return None

# SUPPLIER CRUD
def get_suppliers(db: Session, skip: int = 0, limit: int = 100):
    return db.query(as_suppliers).filter(as_suppliers.supplierStatus == 'Y').offset(skip).limit(limit).all()

# MEMBER CRUD
def get_members(db: Session, skip: int = 0, limit: int = 100):
    return db.query(as_members).offset(skip).limit(limit).all()

# REPORTS
def get_daily_report(db: Session, report_date: date):
    sales = db.query(as_sales_transactions).filter(
        as_sales_transactions.trxDate == report_date
    ).all()
    
    total_sales = sum(s.trxTotal for s in sales)
    total_transactions = len(sales)
    
    return {
        "date": report_date,
        "total_transactions": total_transactions,
        "total_sales": total_sales,
        "transactions": sales
    }

def get_top_products(db: Session, limit: int = 10):
    top = db.query(
        as_sales_detail_transactions.productBarcode,
        func.sum(as_sales_detail_transactions.detailQty).label('total_sold')
    ).group_by(as_sales_detail_transactions.productBarcode).order_by(desc('total_sold')).limit(limit).all()
    
    return top
