from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

import models
import schemas
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/api/members", tags=["members"])


@router.get("", response_model=List[schemas.MemberOut])
def list_members(
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    q = db.query(models.Member)
    if search:
        q = q.filter((models.Member.phone.contains(search)) | (models.Member.name.contains(search)))
    return q.order_by(models.Member.created_at.desc()).limit(50).all()


@router.post("", response_model=schemas.MemberOut)
def create_member(
    data: schemas.MemberCreate,
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    if db.query(models.Member).filter(models.Member.phone == data.phone).first():
        raise HTTPException(status_code=400, detail="该手机号已注册")
    member = models.Member(phone=data.phone, name=data.name or "")
    db.add(member)
    db.commit()
    db.refresh(member)
    return member
