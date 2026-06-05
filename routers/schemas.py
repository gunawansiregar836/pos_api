from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional

class ProductBase(BaseModel):
    productBarcode: str
    productName: str
    supplierID: int
    categoryID: int
    brandID: int
    productBuyPrice: int
    productSalePrice: int
    productDiscount: int = 0
    productStock: int
    productNote: str = ""

class ProductCreate(ProductBase):
    pass

class ProductResponse(ProductBase):
    productID: int
    createdDate: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class SaleDetailCreate(BaseModel):
    productBarcode: str
    detailQty: int
    detailPrice: int

class SaleCreate(BaseModel):
    memberID: str = ""
    trxFullName: str = ""
    trxAddress: str = ""
    trxPhone: str = ""
    trxPay: int
    details: list[SaleDetailCreate]

class SaleResponse(BaseModel):
    invoiceID: str
    trxDate: date
    trxSubtotal: int
    trxDiscount: int
    trxPPN: int
    trxTotal: int
    trxPay: int
    trxChange: int
    trxStatus: str
    
    class Config:
        from_attributes = True

class SupplierBase(BaseModel):
    supplierCode: str
    supplierName: str
    supplierAddress: str
    supplierPhone: str
    supplierContactPerson: str
    supplierCPHp: str

class SupplierCreate(SupplierBase):
    pass

class SupplierResponse(SupplierBase):
    supplierID: int
    
    class Config:
        from_attributes = True

class MemberBase(BaseModel):
    memberCode: str
    memberFullName: str
    memberAddress: str
    memberPhone: str

class MemberCreate(MemberBase):
    pass

class MemberResponse(MemberBase):
    memberID: int
    
    class Config:
        from_attributes = True
