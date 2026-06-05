from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional
import jwt
from pydantic import BaseModel

from database import get_db
from models import as_users
from utils import hash_password, verify_password, generate_invoice

router = APIRouter(prefix="/users", tags=["Users"])

# Secret key untuk JWT (simpan di .env untuk production)
SECRET_KEY = "your-secret-key-change-this-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8 jam

# Schema untuk request/response
class UserLogin(BaseModel):
    username: str
    password: str

class UserCreate(BaseModel):
    userNIP: str
    userFullName: str
    userPhone: str = ""
    userLevel: int = 2  # 1: Admin, 2: Kasir, 3: Gudang
    userName: str
    userPassword: str

class UserResponse(BaseModel):
    userID: int
    userNIP: str
    userFullName: str
    userPhone: str
    userLevel: int
    userBlocked: str
    userName: str
    
    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    userID: int
    userFullName: str
    userLevel: int

class ChangePassword(BaseModel):
    old_password: str
    new_password: str

# Security
security = HTTPBearer()

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

def get_current_user(db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    username = token_data.get("sub")
    user = db.query(as_users).filter(as_users.userName == username).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    if user.userBlocked == 'Y':
        raise HTTPException(status_code=403, detail="User is blocked")
    return user

def require_admin(current_user: as_users = Depends(get_current_user)):
    if current_user.userLevel != 1:
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

# ============ ENDPOINTS ============

@router.post("/login", response_model=TokenResponse)
def login(user_login: UserLogin, db: Session = Depends(get_db)):
    """
    Login user dengan username dan password
    """
    # Cari user berdasarkan username
    user = db.query(as_users).filter(as_users.userName == user_login.username).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    # Cek password (MD5 hash)
    if not verify_password(user_login.password, user.userPassword):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    # Cek apakah user diblokir
    if user.userBlocked == 'Y':
        raise HTTPException(status_code=403, detail="User is blocked")
    
    # Buat access token
    access_token = create_access_token(data={"sub": user.userName})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "userID": user.userID,
        "userFullName": user.userFullName,
        "userLevel": user.userLevel
    }

@router.post("/register", response_model=UserResponse)
def register_user(user_data: UserCreate, db: Session = Depends(get_db), _ = Depends(require_admin)):
    """
    Register user baru (hanya admin)
    """
    # Cek username sudah ada atau belum
    existing = db.query(as_users).filter(as_users.userName == user_data.userName).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    # Cek NIP sudah ada atau belum
    existing_nip = db.query(as_users).filter(as_users.userNIP == user_data.userNIP).first()
    if existing_nip:
        raise HTTPException(status_code=400, detail="NIP already exists")
    
    # Buat user baru
    new_user = as_users(
        userNIP=user_data.userNIP,
        userFullName=user_data.userFullName,
        userPhone=user_data.userPhone,
        userLevel=user_data.userLevel,
        userBlocked='N',
        userName=user_data.userName,
        userPassword=hash_password(user_data.userPassword),
        createdDate=datetime.now(),
        createdUserID=1,
        modifiedDate=datetime.now(),
        modifiedUserID=1
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user

@router.get("/me", response_model=UserResponse)
def get_my_profile(current_user: as_users = Depends(get_current_user)):
    """
    Get profile user yang sedang login
    """
    return current_user

@router.put("/me/password")
def change_my_password(
    password_data: ChangePassword,
    db: Session = Depends(get_db),
    current_user: as_users = Depends(get_current_user)
):
    """
    Ganti password sendiri
    """
    if not verify_password(password_data.old_password, current_user.userPassword):
        raise HTTPException(status_code=400, detail="Old password is incorrect")
    
    current_user.userPassword = hash_password(password_data.new_password)
    current_user.modifiedDate = datetime.now()
    db.commit()
    
    return {"message": "Password changed successfully"}

@router.get("/", response_model=list[UserResponse])
def get_all_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    _ = Depends(require_admin)
):
    """
    Get semua user (hanya admin)
    """
    users = db.query(as_users).offset(skip).limit(limit).all()
    return users

@router.get("/{user_id}", response_model=UserResponse)
def get_user_by_id(
    user_id: int,
    db: Session = Depends(get_db),
    _ = Depends(require_admin)
):
    """
    Get user by ID (hanya admin)
    """
    user = db.query(as_users).filter(as_users.userID == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/{user_id}/block")
def block_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: as_users = Depends(require_admin)
):
    """
    Block user (hanya admin)
    """
    if user_id == current_user.userID:
        raise HTTPException(status_code=400, detail="Cannot block yourself")
    
    user = db.query(as_users).filter(as_users.userID == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.userBlocked = 'Y'
    user.modifiedDate = datetime.now()
    db.commit()
    
    return {"message": f"User {user.userFullName} has been blocked"}

@router.put("/{user_id}/unblock")
def unblock_user(
    user_id: int,
    db: Session = Depends(get_db),
    _ = Depends(require_admin)
):
    """
    Unblock user (hanya admin)
    """
    user = db.query(as_users).filter(as_users.userID == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.userBlocked = 'N'
    user.modifiedDate = datetime.now()
    db.commit()
    
    return {"message": f"User {user.userFullName} has been unblocked"}

@router.put("/{user_id}/level")
def change_user_level(
    user_id: int,
    level: int,
    db: Session = Depends(get_db),
    current_user: as_users = Depends(require_admin)
):
    """
    Change user level (hanya admin)
    Level: 1=Admin, 2=Kasir, 3=Gudang
    """
    if user_id == current_user.userID:
        raise HTTPException(status_code=400, detail="Cannot change your own level")
    
    if level not in [1, 2, 3]:
        raise HTTPException(status_code=400, detail="Level must be 1, 2, or 3")
    
    user = db.query(as_users).filter(as_users.userID == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    user.userLevel = level
    user.modifiedDate = datetime.now()
    db.commit()
    
    level_name = {1: "Admin", 2: "Kasir", 3: "Gudang"}.get(level, "Unknown")
    return {"message": f"User {user.userFullName} level changed to {level_name}"}

@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: as_users = Depends(require_admin)
):
    """
    Delete user (hanya admin)
    """
    if user_id == current_user.userID:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    
    user = db.query(as_users).filter(as_users.userID == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(user)
    db.commit()
    
    return {"message": f"User {user.userFullName} has been deleted"}

@router.post("/logout")
def logout(current_user: as_users = Depends(get_current_user)):
    """
    Logout user (client-side: hapus token)
    """
    return {"message": "Logged out successfully"}
