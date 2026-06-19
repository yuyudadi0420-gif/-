from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

import models
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/dashboard")
def dashboard_summary(store_id: Optional[int] = Query(None), db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    today = datetime.now().date()
    start_today = datetime.combine(today, datetime.min.time())
    start_month = datetime.combine(today.replace(day=1), datetime.min.time())

    txn_q = db.query(models.Transaction)
    if store_id:
        txn_q = txn_q.filter(models.Transaction.store_id == store_id)

    txns_today = txn_q.filter(models.Transaction.created_at >= start_today).all()
    txns_month = txn_q.filter(models.Transaction.created_at >= start_month).all()

    total_products = db.query(models.Product).filter(models.Product.is_active == True).count()

    inv_q = (
        db.query(models.StoreInventory)
        .join(models.Product, models.StoreInventory.product_id == models.Product.id)
        .filter(models.Product.is_active == True)
    )
    if store_id:
        inv_q = inv_q.filter(models.StoreInventory.store_id == store_id)

    low_stock_count = inv_q.filter(models.StoreInventory.stock_quantity <= models.StoreInventory.min_stock).count()

    inventory_value = (
        inv_q.with_entities(func.sum(models.StoreInventory.stock_quantity * models.Product.cost)).scalar() or 0.0
    )

    return {
        "today_sales": sum(t.total_amount for t in txns_today),
        "today_orders": len(txns_today),
        "month_sales": sum(t.total_amount for t in txns_month),
        "month_orders": len(txns_month),
        "total_products": total_products,
        "low_stock_count": low_stock_count,
        "inventory_value": inventory_value,
    }


@router.get("/sales-trend")
def sales_trend(days: int = Query(7, ge=1, le=90), store_id: Optional[int] = Query(None), db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    result = []
    today = datetime.now().date()
    for i in range(days - 1, -1, -1):
        day = today - timedelta(days=i)
        start = datetime.combine(day, datetime.min.time())
        end = start + timedelta(days=1)
        q = db.query(models.Transaction).filter(
            models.Transaction.created_at >= start,
            models.Transaction.created_at < end,
        )
        if store_id:
            q = q.filter(models.Transaction.store_id == store_id)
        txns = q.all()
        result.append({
            "date": day.strftime("%m-%d"),
            "sales": round(sum(t.total_amount for t in txns), 2),
            "orders": len(txns),
        })
    return result


@router.get("/top-products")
def top_products(limit: int = Query(10, ge=1, le=50), days: int = Query(30), store_id: Optional[int] = Query(None), db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    start = datetime.now() - timedelta(days=days)
    q = (
        db.query(
            models.TransactionItem.product_name,
            func.sum(models.TransactionItem.quantity).label("total_qty"),
            func.sum(models.TransactionItem.subtotal).label("total_amount"),
        )
        .join(models.Transaction, models.TransactionItem.transaction_id == models.Transaction.id)
        .filter(models.Transaction.created_at >= start)
    )
    if store_id:
        q = q.filter(models.Transaction.store_id == store_id)
    rows = (
        q.group_by(models.TransactionItem.product_name)
        .order_by(func.sum(models.TransactionItem.subtotal).desc())
        .limit(limit)
        .all()
    )
    return [{"name": r.product_name, "quantity": round(r.total_qty, 2), "amount": round(r.total_amount, 2)} for r in rows]


@router.get("/category-breakdown")
def category_breakdown(days: int = Query(30), store_id: Optional[int] = Query(None), db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    start = datetime.now() - timedelta(days=days)
    q = (
        db.query(
            models.Category.name.label("category"),
            func.sum(models.TransactionItem.subtotal).label("amount"),
        )
        .join(models.Product, models.TransactionItem.product_id == models.Product.id)
        .join(models.Category, models.Product.category_id == models.Category.id)
        .join(models.Transaction, models.TransactionItem.transaction_id == models.Transaction.id)
        .filter(models.Transaction.created_at >= start)
    )
    if store_id:
        q = q.filter(models.Transaction.store_id == store_id)
    rows = (
        q.group_by(models.Category.name)
        .order_by(func.sum(models.TransactionItem.subtotal).desc())
        .all()
    )
    return [{"category": r.category, "amount": round(r.amount, 2)} for r in rows]


@router.get("/profit")
def profit_analysis(days: int = Query(30), store_id: Optional[int] = Query(None), db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    start = datetime.now() - timedelta(days=days)
    q = (
        db.query(
            models.TransactionItem.product_name,
            func.sum(models.TransactionItem.quantity).label("qty"),
            func.sum(models.TransactionItem.subtotal).label("revenue"),
            models.Product.cost,
        )
        .join(models.Product, models.TransactionItem.product_id == models.Product.id)
        .join(models.Transaction, models.TransactionItem.transaction_id == models.Transaction.id)
        .filter(models.Transaction.created_at >= start)
    )
    if store_id:
        q = q.filter(models.Transaction.store_id == store_id)
    rows = q.group_by(models.TransactionItem.product_name, models.Product.cost).all()
    result = []
    for r in rows:
        revenue = round(r.revenue, 2)
        cost_total = round((r.cost or 0) * r.qty, 2)
        profit = round(revenue - cost_total, 2)
        margin = round(profit / revenue * 100, 1) if revenue > 0 else 0
        result.append({
            "name": r.product_name,
            "revenue": revenue,
            "cost": cost_total,
            "profit": profit,
            "margin": margin,
        })
    result.sort(key=lambda x: x["profit"], reverse=True)
    return result[:20]
