import uuid
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

import models
import schemas
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/api/transactions", tags=["transactions"])


def _gen_no() -> str:
    now = datetime.now()
    return f"TXN{now.strftime('%Y%m%d%H%M%S')}{str(uuid.uuid4().int)[:4]}"


@router.post("", response_model=schemas.TransactionOut)
def create_transaction(
    data: schemas.TransactionCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if current_user.role != "admin" and current_user.store_id != data.store_id:
        raise HTTPException(status_code=403, detail="只能在本门店进行收银操作")
    if not data.items:
        raise HTTPException(status_code=400, detail="交易明细不能为空")

    subtotal = sum(item.quantity * item.unit_price for item in data.items)
    discount = data.discount_amount or 0.0
    total = subtotal - discount

    points_earned = 0.0
    if data.member_id:
        member = db.query(models.Member).filter(models.Member.id == data.member_id).first()
        if not member:
            raise HTTPException(status_code=404, detail="会员不存在")
        points_earned = round(max(total, 0))
        member.points += points_earned
        member.total_spent += total

    txn = models.Transaction(
        store_id=data.store_id,
        member_id=data.member_id,
        transaction_no=_gen_no(),
        subtotal=subtotal,
        discount_amount=discount,
        total_amount=total,
        points_earned=points_earned,
        payment_method=data.payment_method or "现金",
        cashier=data.cashier or "收银员",
        note=data.note or "",
    )
    db.add(txn)
    db.flush()

    for item_in in data.items:
        item = models.TransactionItem(
            transaction_id=txn.id,
            product_id=item_in.product_id,
            product_name=item_in.product_name,
            quantity=item_in.quantity,
            unit_price=item_in.unit_price,
            subtotal=item_in.quantity * item_in.unit_price,
        )
        db.add(item)

        if item_in.product_id:
            inv = (
                db.query(models.StoreInventory)
                .filter(
                    models.StoreInventory.store_id == data.store_id,
                    models.StoreInventory.product_id == item_in.product_id,
                )
                .first()
            )
            if inv:
                inv.stock_quantity = max(0, inv.stock_quantity - item_in.quantity)
                movement = models.StockMovement(
                    store_id=data.store_id,
                    product_id=item_in.product_id,
                    movement_type="out",
                    quantity=-item_in.quantity,
                    note=f"销售出库 {txn.transaction_no}",
                )
                db.add(movement)

    db.commit()
    db.refresh(txn)
    return db.query(models.Transaction).options(joinedload(models.Transaction.items), joinedload(models.Transaction.member)).filter(models.Transaction.id == txn.id).first()


@router.get("", response_model=List[schemas.TransactionOut])
def list_transactions(
    store_id: Optional[int] = Query(None),
    limit: int = Query(50),
    offset: int = Query(0),
    db: Session = Depends(get_db),
    _: models.User = Depends(get_current_user),
):
    q = db.query(models.Transaction).options(joinedload(models.Transaction.items), joinedload(models.Transaction.store), joinedload(models.Transaction.member))
    if store_id:
        q = q.filter(models.Transaction.store_id == store_id)
    return (
        q.order_by(models.Transaction.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


@router.get("/today-summary")
def today_summary(store_id: Optional[int] = Query(None), db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    today = datetime.now().date()
    start = datetime.combine(today, datetime.min.time())
    end = start + timedelta(days=1)

    q = db.query(models.Transaction).filter(models.Transaction.created_at >= start, models.Transaction.created_at < end)
    if store_id:
        q = q.filter(models.Transaction.store_id == store_id)
    txns = q.all()
    return {
        "count": len(txns),
        "total": sum(t.total_amount for t in txns),
        "discount": sum(t.discount_amount for t in txns),
    }


@router.get("/{txn_id}", response_model=schemas.TransactionOut)
def get_transaction(txn_id: int, db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    txn = (
        db.query(models.Transaction)
        .options(joinedload(models.Transaction.items))
        .filter(models.Transaction.id == txn_id)
        .first()
    )
    if not txn:
        raise HTTPException(status_code=404, detail="交易记录不存在")
    return txn
