from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from audit import log_action
from auth import get_current_user, require_admin
from database import get_db

router = APIRouter(prefix="/api/stores", tags=["stores"])


@router.get("", response_model=List[schemas.StoreOut])
def list_stores(db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    return db.query(models.Store).order_by(models.Store.id).all()


@router.get("/{store_id}", response_model=schemas.StoreOut)
def get_store(store_id: int, db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    store = db.query(models.Store).filter(models.Store.id == store_id).first()
    if not store:
        raise HTTPException(status_code=404, detail="门店不存在")
    return store


@router.post("", response_model=schemas.StoreOut)
def create_store(data: schemas.StoreCreate, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    if db.query(models.Store).filter(models.Store.name == data.name).first():
        raise HTTPException(status_code=400, detail="门店名称已存在")
    store = models.Store(**data.model_dump())
    db.add(store)
    db.flush()

    # ensure every existing product has a stock record at the new store
    for p in db.query(models.Product).all():
        db.add(models.StoreInventory(store_id=store.id, product_id=p.id, stock_quantity=0, min_stock=10))

    db.commit()
    db.refresh(store)
    log_action(db, current_user, "create", "store", store.id, f"新增门店 {store.name}")
    return store
