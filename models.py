from sqlalchemy import Column, Integer, String, Date, DateTime, Text, CHAR
from database import Base

class as_products(Base):
    __tablename__ = "as_products"
    
    productID = Column(Integer, primary_key=True, autoincrement=True)
    supplierID = Column(Integer)
    categoryID = Column(Integer)
    brandID = Column(Integer)
    productBarcode = Column(String(20))
    productName = Column(String(100))
    productImei = Column(String(50))
    productBuyPrice = Column(Integer)
    productSalePrice = Column(Integer)
    productDiscount = Column(Integer)
    productStock = Column(Integer)
    productNote = Column(Text)
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

class as_sales_transactions(Base):
    __tablename__ = "as_sales_transactions"
    
    trxID = Column(Integer, primary_key=True, autoincrement=True)
    memberID = Column(String(10))
    invoiceID = Column(String(16))
    trxFullName = Column(String(100))
    trxAddress = Column(String(150))
    trxPhone = Column(String(20))
    trxDate = Column(Date)
    trxTotalModal = Column(Integer)
    trxSubtotal = Column(Integer)
    trxDiscount = Column(Integer)
    trxPPN = Column(Integer)
    trxTotal = Column(Integer)
    trxPay = Column(Integer)
    trxChange = Column(Integer)
    trxStatus = Column(CHAR(1))
    trxTerminDate = Column(Date)
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

class as_sales_detail_transactions(Base):
    __tablename__ = "as_sales_detail_transactions"
    
    detailID = Column(Integer, primary_key=True, autoincrement=True)
    invoiceID = Column(String(16))
    productBarcode = Column(String(20))
    detailModal = Column(Integer)
    detailSubtotalModal = Column(Integer)
    detailPrice = Column(Integer)
    detailQty = Column(Integer)
    note = Column(String(100))
    discPercent = Column(Integer)
    discTotal = Column(Integer)
    detailSubtotal = Column(Integer)
    createdDate = Column(DateTime)
    createdUserId = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

class as_suppliers(Base):
    __tablename__ = "as_suppliers"
    
    supplierID = Column(Integer, primary_key=True, autoincrement=True)
    supplierCode = Column(CHAR(4))
    supplierName = Column(String(100))
    supplierAddress = Column(Text)
    supplierPhone = Column(String(20))
    supplierFax = Column(String(20))
    supplierContactPerson = Column(String(100))
    supplierCPHp = Column(String(20))
    supplierStatus = Column(CHAR(1))
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

class as_members(Base):
    __tablename__ = "as_members"
    
    memberID = Column(Integer, primary_key=True, autoincrement=True)
    memberCode = Column(CHAR(5))
    memberFullName = Column(String(100))
    memberAddress = Column(Text)
    memberPhone = Column(String(20))
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

class as_categories(Base):
    __tablename__ = "as_categories"
    
    categoryID = Column(Integer, primary_key=True, autoincrement=True)
    categoryName = Column(String(100))
    categoryStatus = Column(CHAR(1))
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

class as_brands(Base):
    __tablename__ = "as_brands"
    
    brandID = Column(Integer, primary_key=True, autoincrement=True)
    brandName = Column(String(100))
    brandStatus = Column(CHAR(1))
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

class as_users(Base):
    __tablename__ = "as_users"
    
    userID = Column(Integer, primary_key=True, autoincrement=True)
    userNIP = Column(CHAR(4))
    userFullName = Column(String(100))
    userPhone = Column(String(20))
    userLevel = Column(Integer)
    userBlocked = Column(CHAR(1))
    userName = Column(String(32))
    userPassword = Column(String(32))
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

# ============ TABEL PEMBELIAN (BUY) ============
class as_buy_transactions(Base):
    __tablename__ = "as_buy_transactions"
    
    trxID = Column(Integer, primary_key=True, autoincrement=True)
    invoiceBuyID = Column(String(16))
    invoiceSupplier = Column(String(50))
    supplierID = Column(String(10))
    trxFullName = Column(String(100))
    trxAddress = Column(Text)
    trxPhone = Column(String(20))
    trxDate = Column(Date)
    trxSubtotal = Column(Integer)
    trxDiscount = Column(Integer)
    trxTotal = Column(Integer)
    trxDP = Column(Integer)
    trxStatus = Column(CHAR(1))
    trxTerminDate = Column(Date)
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

class as_buy_detail_transactions(Base):
    __tablename__ = "as_buy_detail_transactions"
    
    detailID = Column(Integer, primary_key=True, autoincrement=True)
    invoiceBuyID = Column(String(16))
    productBarcode = Column(String(16))
    detailBuyPrice = Column(Integer)
    detailBuyQty = Column(Integer)
    detailBuySubtotal = Column(Integer)
    createdDate = Column(DateTime)
    createdUserId = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

# ============ TABEL RETUR ============
class as_retur_transactions(Base):
    __tablename__ = "as_retur_transactions"
    
    trxID = Column(Integer, primary_key=True, autoincrement=True)
    invoiceReturID = Column(String(16))
    supplierID = Column(String(10))
    trxFullName = Column(String(100))
    trxAddress = Column(Text)
    trxPhone = Column(String(20))
    trxDate = Column(Date)
    trxTotal = Column(Integer)
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

class as_retur_detail_transactions(Base):
    __tablename__ = "as_retur_detail_transactions"
    
    detailID = Column(Integer, primary_key=True, autoincrement=True)
    invoiceReturID = Column(String(16))
    productBarcode = Column(String(16))
    detailReturPrice = Column(Integer)
    detailReturQty = Column(Integer)
    detailReturSubtotal = Column(Integer)
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

# ============ TABEL HUTANG (DEBTS) ============
class as_debts(Base):
    __tablename__ = "as_debts"
    
    debtID = Column(Integer, primary_key=True, autoincrement=True)
    invoiceID = Column(String(20))
    status = Column(CHAR(1))
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

class as_debts_payment(Base):
    __tablename__ = "as_debts_payment"
    
    paymentID = Column(Integer, primary_key=True, autoincrement=True)
    debtID = Column(Integer)
    debtDate = Column(Date)
    debtPay = Column(Integer)
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

# ============ TABEL STOCK OPNAME ============
class as_stock_opname(Base):
    __tablename__ = "as_stock_opname"
    
    soID = Column(Integer, primary_key=True, autoincrement=True)
    productBarcode = Column(String(16))
    soDate = Column(Date)
    productStock = Column(Integer)
    realStock = Column(Integer)
    status = Column(CHAR(1))
    qty = Column(Integer)
    soDescription = Column(String(100))
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

# ============ TABEL AKUNTANSI ============
class as_accounts(Base):
    __tablename__ = "as_accounts"
    
    accountID = Column(Integer, primary_key=True, autoincrement=True)
    accountCode = Column(String(10))
    accountName = Column(String(50))
    accountStatus = Column(CHAR(1))
    createdDate = Column(DateTime)
    createdUserID = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)

class as_funds(Base):
    __tablename__ = "as_funds"
    
    fundID = Column(Integer, primary_key=True, autoincrement=True)
    accountID = Column(Integer)
    fundDate = Column(Date)
    fundAmount = Column(Integer)
    fundNote = Column(String(150))
    createdDate = Column(DateTime)
    createdUserId = Column(Integer)
    modifiedDate = Column(DateTime)
    modifiedUserID = Column(Integer)
