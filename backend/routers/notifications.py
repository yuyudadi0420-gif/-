from datetime import datetime, timedelta
from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, joinedload

import models
import schemas
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


@router.get("", response_model=List[schemas.NotificationOut])
def list_notifications(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    notifications = []

    # ── Low stock alerts ──────────────────────────────────────────────
    low_stock_q = (
        db.query(models.StoreInventory)
        .options(joinedload(models.StoreInventory.product), joinedload(models.StoreInventory.store))
        .join(models.Product, models.StoreInventory.product_id == models.Product.id)
        .filter(
            models.Product.is_active == True,
            models.StoreInventory.stock_quantity <= models.StoreInventory.min_stock,
        )
    )
    if current_user.role != "admin":
        low_stock_q = low_stock_q.filter(models.StoreInventory.store_id == current_user.store_id)

    for inv in low_stock_q.order_by(models.StoreInventory.stock_quantity).limit(20).all():
        notifications.append(schemas.NotificationOut(
            type="low_stock",
            level="danger" if inv.stock_quantity <= 0 else "warning",
            title="库存预警",
            message=f"{inv.store.name} · {inv.product.name} 库存仅剩 {inv.stock_quantity:.0f} {inv.product.unit}（最低 {inv.min_stock:.0f}）",
            link="/inventory",
        ))

    # ── Expiry alerts ─────────────────────────────────────────────────
    expiry_cutoff = datetime.now() + timedelta(days=7)
    expiry_q = (
        db.query(models.StoreInventory)
        .options(joinedload(models.StoreInventory.product), joinedload(models.StoreInventory.store))
        .filter(
            models.StoreInventory.stock_quantity > 0,
            models.StoreInventory.expiry_date.isnot(None),
            models.StoreInventory.expiry_date <= expiry_cutoff,
        )
    )
    if current_user.role != "admin":
        expiry_q = expiry_q.filter(models.StoreInventory.store_id == current_user.store_id)

    for inv in expiry_q.order_by(models.StoreInventory.expiry_date).limit(20).all():
        days_left = (inv.expiry_date - datetime.now()).days
        expired = days_left < 0
        notifications.append(schemas.NotificationOut(
            type="expiry",
            level="danger" if expired else "warning",
            title="临期预警" if not expired else "已过期",
            message=f"{inv.store.name} · {inv.product.name} 库存 {inv.stock_quantity:.0f} {inv.product.unit}"
                    + (f"已过期" if expired else f"将在 {days_left} 天后到期"),
            link="/inventory",
        ))

    # ── Transfer to-dos ───────────────────────────────────────────────
    transfer_q = db.query(models.StockTransfer).options(
        joinedload(models.StockTransfer.product),
        joinedload(models.StockTransfer.from_store),
        joinedload(models.StockTransfer.to_store),
    )

    if current_user.role == "admin":
        for t in transfer_q.filter(models.StockTransfer.status == "suggested").order_by(models.StockTransfer.created_at.desc()).limit(20).all():
            notifications.append(schemas.NotificationOut(
                type="transfer_approval",
                level="info",
                title="调拨待审批",
                message=f"#{t.id} {t.product.name}：{t.from_store.name} → {t.to_store.name}（{t.quantity:.0f}{t.product.unit}）",
                link="/transfers",
            ))
    else:
        for t in (
            transfer_q.filter(
                models.StockTransfer.status.in_(["suggested", "approved"]),
                (models.StockTransfer.from_store_id == current_user.store_id) | (models.StockTransfer.to_store_id == current_user.store_id),
            )
            .order_by(models.StockTransfer.created_at.desc())
            .limit(20)
            .all()
        ):
            action = "待确认完成" if t.status == "approved" else "待处理"
            notifications.append(schemas.NotificationOut(
                type="transfer_pending",
                level="info",
                title=f"调拨单{action}",
                message=f"#{t.id} {t.product.name}：{t.from_store.name} → {t.to_store.name}（{t.quantity:.0f}{t.product.unit}）",
                link="/transfers",
            ))

    return notifications
