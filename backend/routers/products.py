from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

import models
import schemas
from audit import log_action
from auth import get_current_user, require_admin
from database import get_db

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=List[schemas.ProductOut])
def list_products(
    search: Optional[str] = Query(None),
    category_id: Optional[int] = Query(None),
    active_only: bool = Query(True),
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    q = db.query(models.Product).options(joinedload(models.Product.category))
    if active_only:
        q = q.filter(models.Product.is_active == True)
    if category_id:
        q = q.filter(models.Product.category_id == category_id)
    if search:
        q = q.filter(
            models.Product.name.ilike(f"%{search}%")
            | models.Product.barcode.ilike(f"%{search}%")
        )
    return q.order_by(models.Product.name).all()


@router.get("/{product_id}", response_model=schemas.ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    p = (
        db.query(models.Product)
        .options(joinedload(models.Product.category))
        .filter(models.Product.id == product_id)
        .first()
    )
    if not p:
        raise HTTPException(status_code=404, detail="商品不存在")
    return p


@router.post("", response_model=schemas.ProductOut)
def create_product(data: schemas.ProductCreate, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    if data.barcode and db.query(models.Product).filter(models.Product.barcode == data.barcode).first():
        raise HTTPException(status_code=400, detail="条码已存在")
    p = models.Product(**data.model_dump())
    db.add(p)
    db.flush()

    for store in db.query(models.Store).all():
        db.add(models.StoreInventory(store_id=store.id, product_id=p.id, stock_quantity=0, min_stock=10))

    db.commit()
    db.refresh(p)
    log_action(db, current_user, "create", "product", p.id, f"新增商品 {p.name}")
    return db.query(models.Product).options(joinedload(models.Product.category)).filter(models.Product.id == p.id).first()


@router.put("/{product_id}", response_model=schemas.ProductOut)
def update_product(product_id: int, data: schemas.ProductUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    p = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="商品不存在")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(p, k, v)
    db.commit()
    db.refresh(p)
    log_action(db, current_user, "update", "product", p.id, f"编辑商品 {p.name}")
    return db.query(models.Product).options(joinedload(models.Product.category)).filter(models.Product.id == p.id).first()


@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    p = db.query(models.Product).filter(models.Product.id == product_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="商品不存在")
    p.is_active = False
    db.commit()
    log_action(db, current_user, "delete", "product", p.id, f"下架商品 {p.name}")
    return {"ok": True}
