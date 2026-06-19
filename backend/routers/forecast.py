from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

import models
import schemas
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/api/forecast", tags=["forecast"])

HISTORY_DAYS = 28
RECENT_DAYS = 14
TARGET_COVER_DAYS = 14
PROJECTION_DAYS = 7


@router.get("", response_model=schemas.ForecastOut)
def get_forecast(store_id: int = Query(...), db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    start = datetime.now() - timedelta(days=HISTORY_DAYS)

    # Daily sales per product over the history window
    rows = (
        db.query(
            models.TransactionItem.product_id,
            func.date(models.Transaction.created_at).label("day"),
            func.sum(models.TransactionItem.quantity).label("qty"),
        )
        .join(models.Transaction, models.TransactionItem.transaction_id == models.Transaction.id)
        .filter(
            models.Transaction.store_id == store_id,
            models.Transaction.created_at >= start,
            models.TransactionItem.product_id.isnot(None),
        )
        .group_by(models.TransactionItem.product_id, func.date(models.Transaction.created_at))
        .all()
    )

    # product_id -> {day_str: qty}
    by_product = {}
    daily_totals = {}
    for r in rows:
        by_product.setdefault(r.product_id, {})[r.day] = r.qty
        daily_totals[r.day] = daily_totals.get(r.day, 0) + r.qty

    today = datetime.now().date()
    day_strs = [(today - timedelta(days=i)).isoformat() for i in range(HISTORY_DAYS - 1, -1, -1)]
    recent_days = set(day_strs[-RECENT_DAYS:])
    prior_days = set(day_strs[:-RECENT_DAYS])

    inventories = (
        db.query(models.StoreInventory)
        .options(joinedload(models.StoreInventory.product).joinedload(models.Product.category))
        .join(models.Product, models.StoreInventory.product_id == models.Product.id)
        .filter(models.StoreInventory.store_id == store_id, models.Product.is_active == True)
        .all()
    )

    items = []
    for inv in inventories:
        product = inv.product
        series = by_product.get(product.id, {})
        recent_avg = sum(series.get(d, 0) for d in recent_days) / RECENT_DAYS
        prior_avg = sum(series.get(d, 0) for d in prior_days) / (HISTORY_DAYS - RECENT_DAYS)

        if prior_avg > 0:
            trend_pct = (recent_avg - prior_avg) / prior_avg * 100
        elif recent_avg > 0:
            trend_pct = 100.0
        else:
            trend_pct = 0.0

        # dampen the trend so a single noisy week doesn't dominate the projection
        predicted_daily = max(0.0, recent_avg * (1 + trend_pct / 100 * 0.5))
        predicted_demand = predicted_daily * PROJECTION_DAYS
        days_of_stock = (inv.stock_quantity / predicted_daily) if predicted_daily > 0 else None
        target_stock = predicted_daily * TARGET_COVER_DAYS
        suggested_restock = max(0.0, target_stock - inv.stock_quantity)

        if days_of_stock is not None and days_of_stock < 7:
            urgency = "high"
        elif suggested_restock >= 1:
            urgency = "medium"
        else:
            urgency = "low"

        if recent_avg == 0 and prior_avg == 0 and suggested_restock < 1:
            continue

        items.append(schemas.ForecastItemOut(
            product_id=product.id,
            product_name=product.name,
            unit=product.unit,
            category_name=product.category.name if product.category else None,
            recent_avg_daily=round(recent_avg, 2),
            trend_pct=round(trend_pct, 1),
            predicted_demand_7d=round(predicted_demand, 1),
            current_stock=inv.stock_quantity,
            days_of_stock_left=round(days_of_stock, 1) if days_of_stock is not None else None,
            suggested_restock_qty=round(suggested_restock, 1),
            urgency=urgency,
        ))

    items.sort(key=lambda x: (x.days_of_stock_left if x.days_of_stock_left is not None else 999, -x.suggested_restock_qty))

    # Overall store sales trend + naive projection for the next PROJECTION_DAYS
    history = [{"date": d, "qty": daily_totals.get(d, 0)} for d in day_strs]
    recent_total_avg = sum(daily_totals.get(d, 0) for d in recent_days) / RECENT_DAYS
    prior_total_avg = sum(daily_totals.get(d, 0) for d in prior_days) / (HISTORY_DAYS - RECENT_DAYS)
    if prior_total_avg > 0:
        total_trend_pct = (recent_total_avg - prior_total_avg) / prior_total_avg * 100
    elif recent_total_avg > 0:
        total_trend_pct = 100.0
    else:
        total_trend_pct = 0.0
    predicted_daily_total = max(0.0, recent_total_avg * (1 + total_trend_pct / 100 * 0.5))
    projection = [
        {"date": (today + timedelta(days=i + 1)).isoformat(), "qty": round(predicted_daily_total, 1)}
        for i in range(PROJECTION_DAYS)
    ]

    return schemas.ForecastOut(items=items, history=history, projection=projection, trend_pct=round(total_trend_pct, 1))
