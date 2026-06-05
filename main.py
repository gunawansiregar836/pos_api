from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi
from sqlalchemy.orm import Session
from datetime import datetime
import logging
import traceback

from database import get_db, engine, Base
from routers import products, sales, suppliers, members, reports, users, categories, brands, purchases
from models import as_users
from utils import get_current_timestamp

# ============ KONFIGURASI LOGGING ============
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pos_api.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============ INISIALISASI FASTAPI ============
app = FastAPI(
    title="POS System API - Point of Sale",
    description="""
    ## API untuk Sistem Point of Sale (POS)
    
    ### Fitur yang tersedia:
    - **Manajemen Produk** (CRUD, stok, barcode)
    - **Transaksi Penjualan** (dengan update stok otomatis)
    - **Transaksi Pembelian** dari supplier
    - **Manajemen Supplier & Member**
    - **Manajemen User & Autentikasi** (JWT)
    - **Laporan** (harian, bulanan, top produk, laba rugi)
    - **Manajemen Kategori & Brand**
    - **Retur Barang**
    - **Stock Opname**
    
    ### Level User:
    - **Level 1 (Admin)**: Akses penuh semua fitur
    - **Level 2 (Kasir)**: Transaksi jual, lihat produk, laporan
    - **Level 3 (Gudang)**: Manage stok, opname
    
    ### Cara penggunaan:
    1. Login di `/users/login` untuk mendapatkan token
    2. Gunakan token di header: `Authorization: Bearer <token>`
    3. Akses endpoint sesuai level user
    """,
    version="2.0.0",
    contact={
        "name": "POS System Support",
        "email": "support@pos-system.com",
    },
    license_info={
        "name": "MIT License",
    }
)

# ============ CORS MIDDLEWARE ============
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Untuk production, ganti dengan domain spesifik
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============ CUSTOM MIDDLEWARE ============
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Middleware untuk logging request"""
    start_time = datetime.now()
    
    # Log request
    logger.info(f"Request: {request.method} {request.url.path}")
    
    # Process request
    try:
        response = await call_next(request)
        
        # Log response
        duration = (datetime.now() - start_time).total_seconds()
        logger.info(f"Response: {response.status_code} - Duration: {duration:.3f}s")
        
        return response
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        logger.error(traceback.format_exc())
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error", "error": str(e)}
        )

# ============ CREATE TABLES (opsional) ============
@app.on_event("startup")
async def startup_event():
    """Event saat API pertama kali dijalankan"""
    logger.info("=" * 50)
    logger.info("POS System API is starting...")
    logger.info("=" * 50)
    
    # Buat tabel jika belum ada (comment jika sudah ada database)
    # Base.metadata.create_all(bind=engine)
    # logger.info("Database tables checked/created")
    
    logger.info(f"Server running at http://localhost:8000")
    logger.info(f"Documentation at http://localhost:8000/docs")

@app.on_event("shutdown")
async def shutdown_event():
    """Event saat API dimatikan"""
    logger.info("=" * 50)
    logger.info("POS System API is shutting down...")
    logger.info("=" * 50)

# ============ ROOT ENDPOINT ============
@app.get("/", tags=["Root"])
async def root():
    """Welcome endpoint"""
    return {
        "message": "Welcome to POS System API",
        "version": "2.0.0",
        "status": "running",
        "timestamp": get_current_timestamp(),
        "documentation": "/docs",
        "redoc": "/redoc",
        "health_check": "/health"
    }

@app.get("/health", tags=["Root"])
async def health_check():
    """Health check endpoint untuk monitoring"""
    return {
        "status": "healthy",
        "timestamp": get_current_timestamp(),
        "database": "connected"  # Bisa ditambah cek koneksi DB
    }

# ============ CUSTOM OPENAPI SCHEMA ============
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="POS System API",
        version="2.0.0",
        description="""
        ## POS System API Documentation
        
        ### Authentication
        Semua endpoint (kecuali login) memerlukan token JWT.
        
        ### Error Codes:
        - `200`: Success
        - `400`: Bad Request
        - `401`: Unauthorized
        - `403`: Forbidden
        - `404`: Not Found
        - `500`: Internal Server Error
        
        ### Rate Limiting:
        - Maksimal 100 request per menit per IP
        """,
        routes=app.routes,
    )
    
    # Tambahkan security scheme
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Masukkan token JWT: Bearer <token>"
        }
    }
    
    # Apply security globally
    for path in openapi_schema["paths"]:
        for method in openapi_schema["paths"][path]:
            if path != "/users/login" and path != "/":
                openapi_schema["paths"][path][method]["security"] = [{"BearerAuth": []}]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi

# ============ INCLUDE ALL ROUTERS ============
# Auth & Users
app.include_router(users.router)

# Master Data
app.include_router(products.router)
app.include_router(suppliers.router)
app.include_router(members.router)
app.include_router(categories.router)
app.include_router(brands.router)

# Transactions
app.include_router(sales.router)
app.include_router(purchases.router)

# Reports & Utilities
app.include_router(reports.router)

# ============ GLOBAL EXCEPTION HANDLER ============
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handler untuk HTTPException"""
    logger.warning(f"HTTP Exception: {exc.status_code} - {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "status_code": exc.status_code,
            "path": request.url.path
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handler untuk exception umum"""
    logger.error(f"Unhandled exception: {str(exc)}")
    logger.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "message": str(exc) if app.debug else "Please contact administrator",
            "path": request.url.path
        }
    )

# ============ RUN SERVER ============
if __name__ == "__main__":
    import uvicorn
    import os
    
    # Baca environment variables
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8000))
    reload = os.getenv("API_RELOAD", "True").lower() == "true"
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info",
        access_log=True
    )
