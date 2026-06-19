from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

import models
import schemas
from audit import log_action
from auth import get_current_user, require_admin
from database import get_db

router = APIRouter(prefix="/api/transfers", tags=["transfers"])

VELOCITY_WINDOW_DAYS = 14
TARGET_COVER_DAYS = 14
SURPLUS_DAYS_THRESHOLD = 21
SHORTAGE_DAYS_THRESHOLD = 5


def _build_recommendations(db: Session) -> List[schemas.TransferRecommendationOut]:
    stores = {s.id: s for s in db.query(models.Store).all()}
    products = {p.id: p for p in db.query(models.Product).filter(models.Product.is_active == True).all()}

    inventories = (
        db.query(models.StoreInventory)
        .filter(models.StoreInventory.product_id.in_(products.keys()))
        .all()
    )

    start = datetime.now() - timedelta(days=VELOCITY_WINDOW_DAYS)
    sales_rows = (
        db.query(
            models.Transaction.store_id,
            models.TransactionItem.product_id,
            func.sum(models.TransactionItem.quantity).label("qty"),
        )
        .join(models.Transaction, models.TransactionItem.transaction_id == models.Transaction.id)
        .filter(models.Transaction.created_at >= start, models.TransactionItem.product_id.isnot(None))
        .group_by(models.Transaction.store_id, models.TransactionItem.product_id)
        .all()
    )
    velocity = {(r.store_id, r.product_id): r.qty / VELOCITY_WINDOW_DAYS for r in sales_rows}

    # group inventories by product
    by_product = {}
    for inv in inventories:
        if inv.product_id not in products or inv.store_id not in stores:
            continue
        by_product.setdefault(inv.product_id, []).append(inv)

    recommendations = []

    for product_id, invs in by_product.items():
        product = products[product_id]
        surplus_list = []
        deficit_list = []

        for inv in invs:
            v = velocity.get((inv.store_id, product_id), 0.0)
            target_qty = max(inv.min_stock, v * TARGET_COVER_DAYS)
            days_of_stock = (inv.stock_quantity / v) if v > 0 else None

            is_surplus = (v == 0 and inv.stock_quantity > 2 * inv.min_stock) or (
                v > 0 and days_of_stock is not None and days_of_stock > SURPLUS_DAYS_THRESHOLD and inv.stock_quantity > inv.min_stock
            )
            is_deficit = inv.stock_quantity <= inv.min_stock or (
                v > 0 and days_of_stock is not None and days_of_stock < SHORTAGE_DAYS_THRESHOLD
            )

            if is_surplus:
                surplus_qty = inv.stock_quantity - target_qty
                if surplus_qty >= 1:
                    surplus_list.append({
                        "store_id": inv.store_id,
                        "remaining": surplus_qty,
                        "stock_quantity": inv.stock_quantity,
                        "velocity": v,
                        "days_of_stock": days_of_stock,
                    })
            elif is_deficit:
                deficit_qty = target_qty - inv.stock_quantity
                if deficit_qty >= 1:
                    deficit_list.append({
                        "store_id": inv.store_id,
                        "remaining": deficit_qty,
                        "stock_quantity": inv.stock_quantity,
                        "velocity": v,
                        "days_of_stock": days_of_stock,
                    })

        surplus_list.sort(key=lambda x: x["remaining"], reverse=True)
        deficit_list.sort(key=lambda x: x["remaining"], reverse=True)

        si, di = 0, 0
        while si < len(surplus_list) and di < len(deficit_list):
            s = surplus_list[si]
            d = deficit_list[di]
            qty = min(s["remaining"], d["remaining"])
            if qty < 1:
                break

            from_store = stores[s["store_id"]]
            to_store = stores[d["store_id"]]

            if s["velocity"] == 0:
                from_desc = f"{from_store.name}该商品近{VELOCITY_WINDOW_DAYS}天无销量，积压库存 {s['stock_quantity']:.0f} {product.unit}"
            else:
                from_desc = f"{from_store.name}库存可满足约 {s['days_of_stock']:.0f} 天用量，明显高于安全水平"

            if d["velocity"] > 0 and d["days_of_stock"] is not None:
                to_desc = f"{to_store.name}库存仅可支撑约 {d['days_of_stock']:.0f} 天，低于安全线"
            else:
                to_desc = f"{to_store.name}库存 {d['stock_quantity']:.0f} {product.unit} 已低于预警线"

            reason = f"{from_desc}；{to_desc}，建议从{from_store.name}调拨 {qty:.0f}{product.unit}至{to_store.name}。"

            recommendations.append(schemas.TransferRecommendationOut(
                product_id=product_id,
                product_name=product.name,
                unit=product.unit,
                from_store_id=from_store.id,
                from_store_name=from_store.name,
                to_store_id=to_store.id,
                to_store_name=to_store.name,
                quantity=round(qty, 1),
                reason=reason,
            ))

            s["remaining"] -= qty
            d["remaining"] -= qty
            if s["remaining"] < 1:
                si += 1
            if d["remaining"] < 1:
                di += 1

    return recommendations


@router.get("/recommendations", response_model=List[schemas.TransferRecommendationOut])
def get_recommendations(db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    return _build_recommendations(db)


@router.get("", response_model=List[schemas.StockTransferOut])
def list_transfers(
    status: Optional[str] = Query(None),
    store_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    q = db.query(models.StockTransfer).options(
        joinedload(models.StockTransfer.product),
        joinedload(models.StockTransfer.from_store),
        joinedload(models.StockTransfer.to_store),
    )
    if status:
        q = q.filter(models.StockTransfer.status == status)
    if store_id:
        q = q.filter(
            (models.StockTransfer.from_store_id == store_id) | (models.StockTransfer.to_store_id == store_id)
        )
    return q.order_by(models.StockTransfer.created_at.desc()).all()


@router.post("", response_model=schemas.StockTransferOut)
def create_transfer(data: schemas.StockTransferCreate, db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    if data.from_store_id == data.to_store_id:
        raise HTTPException(status_code=400, detail="调出门店和调入门店不能相同")
    if not db.query(models.Product).filter(models.Product.id == data.product_id).first():
        raise HTTPException(status_code=404, detail="商品不存在")
    for sid in (data.from_store_id, data.to_store_id):
        if not db.query(models.Store).filter(models.Store.id == sid).first():
            raise HTTPException(status_code=404, detail="门店不存在")

    transfer = models.StockTransfer(
        product_id=data.product_id,
        from_store_id=data.from_store_id,
        to_store_id=data.to_store_id,
        quantity=data.quantity,
        note=data.note or "",
        status="suggested",
    )
    db.add(transfer)
    db.commit()
    db.refresh(transfer)
    return (
        db.query(models.StockTransfer)
        .options(
            joinedload(models.StockTransfer.product),
            joinedload(models.StockTransfer.from_store),
            joinedload(models.StockTransfer.to_store),
        )
        .filter(models.StockTransfer.id == transfer.id)
        .first()
    )


@router.put("/{transfer_id}/status", response_model=schemas.StockTransferOut)
def update_transfer_status(
    transfer_id: int,
    data: schemas.StockTransferStatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    transfer = db.query(models.StockTransfer).filter(models.StockTransfer.id == transfer_id).first()
    if not transfer:
        raise HTTPException(status_code=404, detail="调拨单不存在")

    valid_transitions = {
        "suggested": {"approved", "cancelled"},
        "approved": {"completed", "cancelled"},
    }
    if data.status not in valid_transitions.get(transfer.status, set()):
        raise HTTPException(status_code=400, detail=f"无法从状态 {transfer.status} 变更为 {data.status}")

    if data.status == "approved":
        if current_user.role != "admin":
            raise HTTPException(status_code=403, detail="仅总部管理员可审批调拨单")
    else:  # completed | cancelled
        is_related_staff = current_user.store_id in (transfer.from_store_id, transfer.to_store_id)
        if current_user.role != "admin" and not is_related_staff:
            raise HTTPException(status_code=403, detail="只能操作与本门店相关的调拨单")

    if data.status == "completed":
        from_inv = (
            db.query(models.StoreInventory)
            .filter(
                models.StoreInventory.store_id == transfer.from_store_id,
                models.StoreInventory.product_id == transfer.product_id,
            )
            .first()
        )
        to_inv = (
            db.query(models.StoreInventory)
            .filter(
                models.StoreInventory.store_id == transfer.to_store_id,
                models.StoreInventory.product_id == transfer.product_id,
            )
            .first()
        )
        if not from_inv or from_inv.stock_quantity < transfer.quantity:
            raise HTTPException(status_code=400, detail="调出门店库存不足，无法完成调拨")
        if not to_inv:
            raise HTTPException(status_code=404, detail="调入门店暂无该商品库存记录")

        from_inv.stock_quantity -= transfer.quantity
        to_inv.stock_quantity += transfer.quantity

        db.add(models.StockMovement(
            store_id=transfer.from_store_id,
            product_id=transfer.product_id,
            movement_type="out",
            quantity=-transfer.quantity,
            note=f"调拨出库 #{transfer.id} → {transfer.to_store_id}",
        ))
        db.add(models.StockMovement(
            store_id=transfer.to_store_id,
            product_id=transfer.product_id,
            movement_type="in",
            quantity=transfer.quantity,
            note=f"调拨入库 #{transfer.id} ← {transfer.from_store_id}",
        ))
        transfer.completed_at = datetime.now()

    transfer.status = data.status
    db.commit()
    db.refresh(transfer)
    action = {"approved": "approve", "completed": "complete", "cancelled": "cancel"}.get(data.status, "update")
    log_action(db, current_user, action, "transfer", transfer.id, f"调拨单 #{transfer.id} 状态变更为 {data.status}")
    return (
        db.query(models.StockTransfer)
        .options(
            joinedload(models.StockTransfer.product),
            joinedload(models.StockTransfer.from_store),
            joinedload(models.StockTransfer.to_store),
        )
        .filter(models.StockTransfer.id == transfer.id)
        .first()
    )
