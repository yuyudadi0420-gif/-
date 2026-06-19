from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

import models
import schemas
from audit import log_action
from auth import get_current_user, require_admin
from database import get_db

router = APIRouter(prefix="/api", tags=["procurement"])


# ── Suppliers ─────────────────────────────────────────────────────────────────

@router.get("/suppliers", response_model=List[schemas.SupplierOut])
def list_suppliers(db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    return db.query(models.Supplier).order_by(models.Supplier.name).all()


@router.post("/suppliers", response_model=schemas.SupplierOut)
def create_supplier(
    data: schemas.SupplierCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_admin),
):
    if db.query(models.Supplier).filter(models.Supplier.name == data.name).first():
        raise HTTPException(status_code=400, detail="供应商名称已存在")
    supplier = models.Supplier(**data.model_dump())
    db.add(supplier)
    db.commit()
    db.refresh(supplier)
    log_action(db, current_user, "create", "supplier", supplier.id, f"新增供应商 {supplier.name}")
    return supplier


# ── Purchase Orders ──────────────────────────────────────────────────────────

def _po_query(db: Session):
    return db.query(models.PurchaseOrder).options(
        joinedload(models.PurchaseOrder.supplier),
        joinedload(models.PurchaseOrder.store),
        joinedload(models.PurchaseOrder.items).joinedload(models.PurchaseOrderItem.product),
    )


@router.get("/purchase-orders", response_model=List[schemas.PurchaseOrderOut])
def list_purchase_orders(
    store_id: Optional[int] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    q = _po_query(db)
    if store_id:
        q = q.filter(models.PurchaseOrder.store_id == store_id)
    if status:
        q = q.filter(models.PurchaseOrder.status == status)
    return q.order_by(models.PurchaseOrder.created_at.desc()).all()


@router.post("/purchase-orders", response_model=schemas.PurchaseOrderOut)
def create_purchase_order(
    data: schemas.PurchaseOrderCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if current_user.role != "admin" and current_user.store_id != data.store_id:
        raise HTTPException(status_code=403, detail="只能为本门店创建采购单")
    if not data.items:
        raise HTTPException(status_code=400, detail="采购单至少包含一项商品")
    if not db.query(models.Supplier).filter(models.Supplier.id == data.supplier_id).first():
        raise HTTPException(status_code=404, detail="供应商不存在")
    if not db.query(models.Store).filter(models.Store.id == data.store_id).first():
        raise HTTPException(status_code=404, detail="门店不存在")

    order_no = f"PO{datetime.now().strftime('%Y%m%d%H%M%S')}{data.store_id:02d}"
    order = models.PurchaseOrder(
        order_no=order_no,
        supplier_id=data.supplier_id,
        store_id=data.store_id,
        note=data.note or "",
        status="draft",
    )
    db.add(order)
    db.flush()

    for item in data.items:
        if not db.query(models.Product).filter(models.Product.id == item.product_id).first():
            raise HTTPException(status_code=404, detail=f"商品#{item.product_id} 不存在")
        db.add(models.PurchaseOrderItem(
            purchase_order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            unit_cost=item.unit_cost or 0.0,
        ))

    db.commit()
    log_action(db, current_user, "create", "purchase_order", order.id, f"新增采购单 {order.order_no}")
    return _po_query(db).filter(models.PurchaseOrder.id == order.id).first()


@router.put("/purchase-orders/{order_id}/status", response_model=schemas.PurchaseOrderOut)
def update_purchase_order_status(
    order_id: int,
    data: schemas.PurchaseOrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    order = _po_query(db).filter(models.PurchaseOrder.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="采购单不存在")

    if current_user.role != "admin" and current_user.store_id != order.store_id:
        raise HTTPException(status_code=403, detail="只能操作本门店的采购单")

    valid_transitions = {
        "draft": {"ordered", "cancelled"},
        "ordered": {"received", "cancelled"},
    }
    if data.status not in valid_transitions.get(order.status, set()):
        raise HTTPException(status_code=400, detail=f"无法从状态 {order.status} 变更为 {data.status}")

    if data.status == "received":
        for item in order.items:
            inv = (
                db.query(models.StoreInventory)
                .filter(
                    models.StoreInventory.store_id == order.store_id,
                    models.StoreInventory.product_id == item.product_id,
                )
                .first()
            )
            if not inv:
                inv = models.StoreInventory(
                    store_id=order.store_id,
                    product_id=item.product_id,
                    stock_quantity=0.0,
                )
                db.add(inv)
                db.flush()

            inv.stock_quantity += item.quantity
            if item.product.shelf_life_days:
                inv.expiry_date = datetime.now() + timedelta(days=item.product.shelf_life_days)

            db.add(models.StockMovement(
                store_id=order.store_id,
                product_id=item.product_id,
                movement_type="in",
                quantity=item.quantity,
                note=f"采购入库 {order.order_no}",
            ))
        order.received_at = datetime.now()

    order.status = data.status
    db.commit()
    action = {"ordered": "order", "received": "receive", "cancelled": "cancel"}.get(data.status, "update")
    log_action(db, current_user, action, "purchase_order", order.id, f"采购单 {order.order_no} 状态变更为 {data.status}")
    return _po_query(db).filter(models.PurchaseOrder.id == order.id).first()
