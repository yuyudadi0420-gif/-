from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

import models
import schemas
from audit import log_action
from auth import create_access_token, get_current_user, hash_password, require_admin, verify_password
from database import get_db

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=schemas.Token)
def login(data: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == data.username).first()
    if not user or not user.is_active or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    token = create_access_token({"sub": user.username})
    user_out = (
        db.query(models.User)
        .options(joinedload(models.User.store))
        .filter(models.User.id == user.id)
        .first()
    )
    return schemas.Token(access_token=token, user=user_out)


@router.get("/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    return (
        db.query(models.User)
        .options(joinedload(models.User.store))
        .filter(models.User.id == current_user.id)
        .first()
    )


@router.get("/users", response_model=List[schemas.UserOut])
def list_users(db: Session = Depends(get_db), _: models.User = Depends(require_admin)):
    return (
        db.query(models.User)
        .options(joinedload(models.User.store))
        .order_by(models.User.id)
        .all()
    )


@router.post("/users", response_model=schemas.UserOut)
def create_user(data: schemas.UserCreate, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    if db.query(models.User).filter(models.User.username == data.username).first():
        raise HTTPException(status_code=400, detail="用户名已存在")
    if data.role not in ("admin", "staff"):
        raise HTTPException(status_code=400, detail="角色只能是 admin 或 staff")
    if data.role == "staff" and not data.store_id:
        raise HTTPException(status_code=400, detail="门店员工必须指定所属门店")
    if data.store_id is not None and not db.query(models.Store).filter(models.Store.id == data.store_id).first():
        raise HTTPException(status_code=404, detail="门店不存在")

    user = models.User(
        username=data.username,
        hashed_password=hash_password(data.password),
        full_name=data.full_name or "",
        role=data.role,
        store_id=data.store_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    log_action(db, current_user, "create", "user", user.id, f"创建用户 {user.username}（{user.role}）")
    return (
        db.query(models.User)
        .options(joinedload(models.User.store))
        .filter(models.User.id == user.id)
        .first()
    )
