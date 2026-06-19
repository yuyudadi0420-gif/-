from datetime import datetime, timedelta
from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

import models
import schemas
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/api/pricing", tags=["pricing"])

VELOCITY_WINDOW_DAYS = 14
SLOW_MOVING_DAYS_THRESHOLD = 30  # days of stock left at current velocity


@router.get("/suggestions", response_model=List[schemas.PricingSuggestionOut])
def get_pricing_suggestions(store_id: int = Query(...), db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    now = datetime.now()
    start = now - timedelta(days=VELOCITY_WINDOW_DAYS)

    sales_rows = (
        db.query(
            models.TransactionItem.product_id,
            func.sum(models.TransactionItem.quantity).label("qty"),
        )
        .join(models.Transaction, models.TransactionItem.transaction_id == models.Transaction.id)
        .filter(
            models.Transaction.store_id == store_id,
            models.Transaction.created_at >= start,
            models.TransactionItem.product_id.isnot(None),
        )
        .group_by(models.TransactionItem.product_id)
        .all()
    )
    velocity = {r.product_id: r.qty / VELOCITY_WINDOW_DAYS for r in sales_rows}

    inventories = (
        db.query(models.StoreInventory)
        .options(joinedload(models.StoreInventory.product).joinedload(models.Product.category))
        .join(models.Product, models.StoreInventory.product_id == models.Product.id)
        .filter(
            models.StoreInventory.store_id == store_id,
            models.Product.is_active == True,
            models.StoreInventory.stock_quantity > 0,
        )
        .all()
    )

    suggestions = []
    for inv in inventories:
        product = inv.product
        v = velocity.get(product.id, 0.0)

        expiry_discount = 0
        days_left = None
        expiry_reason = None
        if inv.expiry_date is not None:
            days_left = (inv.expiry_date - now).days
            if days_left <= 0:
                expiry_discount, expiry_reason = 50, "商品已临近/超过保质期，建议大幅促销清仓"
            elif days_left <= 3:
                expiry_discount, expiry_reason = 40, f"距到期仅 {days_left} 天，建议加大折扣加速售出"
            elif days_left <= 7:
                expiry_discount, expiry_reason = 20, f"距到期还有 {days_left} 天，建议适度折扣"

        slow_discount = 0
        slow_reason = None
        days_of_stock = (inv.stock_quantity / v) if v > 0 else None
        if v == 0 and inv.stock_quantity > inv.min_stock * 1.5:
            slow_discount, slow_reason = 15, f"近{VELOCITY_WINDOW_DAYS}天无销量，库存积压 {inv.stock_quantity:.0f} {product.unit}，建议促销动销"
        elif days_of_stock is not None and days_of_stock > SLOW_MOVING_DAYS_THRESHOLD:
            slow_discount, slow_reason = 10, f"按当前销售速度可用 {days_of_stock:.0f} 天，明显滞销，建议小幅折扣"

        if expiry_discount >= slow_discount:
            discount, reason = expiry_discount, expiry_reason
        else:
            discount, reason = slow_discount, slow_reason

        if discount <= 0:
            continue

        if expiry_discount > 0 and slow_discount > 0 and discount == expiry_discount:
            reason = f"{reason}；同时该商品近期销售也偏慢"

        suggestions.append(schemas.PricingSuggestionOut(
            product_id=product.id,
            product_name=product.name,
            unit=product.unit,
            category_name=product.category.name if product.category else None,
            current_price=product.price,
            current_stock=inv.stock_quantity,
            expiry_date=inv.expiry_date,
            days_left=days_left,
            reason=reason,
            suggested_discount_pct=discount,
            suggested_price=round(product.price * (1 - discount / 100), 2),
        ))

    suggestions.sort(key=lambda x: -x.suggested_discount_pct)
    return suggestions
