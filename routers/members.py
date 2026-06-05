from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import as_members
from schemas import MemberCreate, MemberResponse
from utils import get_current_timestamp, generate_member_code
from datetime import datetime

router = APIRouter(prefix="/members", tags=["Members"])

@router.get("/", response_model=list[MemberResponse])
def get_all_members(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    members = db.query(as_members).offset(skip).limit(limit).all()
    return members

@router.post("/", response_model=MemberResponse)
def create_member(member: MemberCreate, db: Session = Depends(get_db)):
    new_member = as_members(
        memberCode=generate_member_code(),
        memberFullName=member.memberFullName,
        memberAddress=member.memberAddress,
        memberPhone=member.memberPhone,
        createdDate=datetime.now(),
        createdUserID=1,
        modifiedDate=datetime.now(),
        modifiedUserID=1
    )
    db.add(new_member)
    db.commit()
    db.refresh(new_member)
    return new_member
