from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

import models
import schemas
from audit import log_action
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/api/inventory", tags=["inventory"])


@router.get("", response_model=List[schemas.StoreInventoryOut])
def list_inventory(
    store_id: int = Query(...),
    low_stock_only: bool = Query(False),
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    q = (
        db.query(models.StoreInventory)
        .options(joinedload(models.StoreInventory.product).joinedload(models.Product.category))
        .join(models.Product, models.StoreInventory.product_id == models.Product.id)
        .filter(models.StoreInventory.store_id == store_id, models.Product.is_active == True)
    )
    if low_stock_only:
        q = q.filter(models.StoreInventory.stock_quantity <= models.StoreInventory.min_stock)
    return q.order_by(models.Product.name).all()


@router.get("/alerts", response_model=List[schemas.StoreInventoryOut])
def low_stock_alerts(store_id: int = Query(...), db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    return (
        db.query(models.StoreInventory)
        .options(joinedload(models.StoreInventory.product).joinedload(models.Product.category))
        .join(models.Product, models.StoreInventory.product_id == models.Product.id)
        .filter(
            models.StoreInventory.store_id == store_id,
            models.Product.is_active == True,
            models.StoreInventory.stock_quantity <= models.StoreInventory.min_stock,
        )
        .order_by(models.StoreInventory.stock_quantity)
        .all()
    )


@router.post("/adjust")
def adjust_stock(
    data: schemas.StockAdjustRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if current_user.role != "admin" and current_user.store_id != data.store_id:
        raise HTTPException(status_code=403, detail="只能调整本门店的库存")

    inv = (
        db.query(models.StoreInventory)
        .filter(models.StoreInventory.store_id == data.store_id, models.StoreInventory.product_id == data.product_id)
        .first()
    )
    if not inv:
        raise HTTPException(status_code=404, detail="该门店暂无此商品库存记录")

    inv.stock_quantity += data.quantity
    if inv.stock_quantity < 0:
        raise HTTPException(status_code=400, detail="库存不足，无法扣减")

    if data.movement_type == "in" and data.quantity > 0:
        product = db.query(models.Product).filter(models.Product.id == data.product_id).first()
        if product and product.shelf_life_days:
            inv.expiry_date = datetime.now() + timedelta(days=product.shelf_life_days)

    movement = models.StockMovement(
        store_id=data.store_id,
        product_id=data.product_id,
        movement_type=data.movement_type,
        quantity=data.quantity,
        note=data.note or "",
    )
    db.add(movement)
    db.commit()
    log_action(
        db, current_user, "adjust", "inventory", inv.id,
        f"门店#{data.store_id} 商品#{data.product_id} {data.movement_type} {data.quantity:+g}（{data.note or ''}）",
    )
    return {"ok": True, "new_stock": inv.stock_quantity}


@router.get("/expiring", response_model=List[schemas.StoreInventoryOut])
def expiring_inventory(
    store_id: int = Query(...),
    days: int = Query(30),
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    cutoff = datetime.now() + timedelta(days=days)
    return (
        db.query(models.StoreInventory)
        .options(joinedload(models.StoreInventory.product).joinedload(models.Product.category))
        .join(models.Product, models.StoreInventory.product_id == models.Product.id)
        .filter(
            models.StoreInventory.store_id == store_id,
            models.StoreInventory.stock_quantity > 0,
            models.StoreInventory.expiry_date.isnot(None),
            models.StoreInventory.expiry_date <= cutoff,
        )
        .order_by(models.StoreInventory.expiry_date)
        .all()
    )


@router.get("/movements", response_model=List[schemas.StockMovementOut])
def stock_movements(
    store_id: Optional[int] = Query(None),
    product_id: Optional[int] = Query(None),
    limit: int = Query(100),
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    q = db.query(models.StockMovement).options(
        joinedload(models.StockMovement.product), joinedload(models.StockMovement.store)
    )
    if store_id:
        q = q.filter(models.StockMovement.store_id == store_id)
    if product_id:
        q = q.filter(models.StockMovement.product_id == product_id)
    return q.order_by(models.StockMovement.created_at.desc()).limit(limit).all()
