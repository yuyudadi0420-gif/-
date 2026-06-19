from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

import models
import schemas
from auth import get_current_user
from database import get_db

router = APIRouter(prefix="/api/diagnosis", tags=["diagnosis"])

LOOKBACK_DAYS = 35
BASELINE_OCCURRENCES = 4
ITEM_CHANGE_THRESHOLD = 30  # percent
WEEKDAY_NAMES = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]


@router.get("", response_model=schemas.DiagnosisOut)
def get_diagnosis(store_id: int = Query(...), db: Session = Depends(get_db), _: models.User = Depends(get_current_user)):
    start = datetime.now() - timedelta(days=LOOKBACK_DAYS)

    # total sales per day
    daily_rows = (
        db.query(
            func.date(models.Transaction.created_at).label("day"),
            func.sum(models.Transaction.total_amount).label("total"),
        )
        .filter(models.Transaction.store_id == store_id, models.Transaction.created_at >= start)
        .group_by(func.date(models.Transaction.created_at))
        .all()
    )
    daily_totals = {r.day: r.total for r in daily_rows}

    if not daily_totals:
        return schemas.DiagnosisOut(
            date=datetime.now().date().isoformat(),
            weekday=WEEKDAY_NAMES[datetime.now().weekday()],
            yesterday_total=0, avg_total=0, total_change_pct=0,
            status="normal", items=[],
            narrative="近期暂无销售数据，无法进行异动诊断。",
        )

    target_date_str = max(daily_totals.keys())
    target_date = datetime.strptime(target_date_str, "%Y-%m-%d").date()
    target_weekday = target_date.weekday()

    # find up to BASELINE_OCCURRENCES prior dates with the same weekday
    baseline_dates = []
    d = target_date - timedelta(days=1)
    while d >= target_date - timedelta(days=LOOKBACK_DAYS) and len(baseline_dates) < BASELINE_OCCURRENCES:
        if d.weekday() == target_weekday:
            baseline_dates.append(d.isoformat())
        d -= timedelta(days=1)

    target_total = daily_totals.get(target_date_str, 0.0)
    if baseline_dates:
        avg_total = sum(daily_totals.get(d, 0.0) for d in baseline_dates) / len(baseline_dates)
    else:
        avg_total = 0.0

    if avg_total > 0:
        total_change_pct = (target_total - avg_total) / avg_total * 100
    elif target_total > 0:
        total_change_pct = 100.0
    else:
        total_change_pct = 0.0

    abs_change = abs(total_change_pct)
    if abs_change >= 30:
        status = "alert"
    elif abs_change >= 15:
        status = "warning"
    else:
        status = "normal"

    # per-product quantities for target date and baseline dates
    product_rows = (
        db.query(
            models.TransactionItem.product_id,
            models.TransactionItem.product_name,
            func.date(models.Transaction.created_at).label("day"),
            func.sum(models.TransactionItem.quantity).label("qty"),
        )
        .join(models.Transaction, models.TransactionItem.transaction_id == models.Transaction.id)
        .filter(
            models.Transaction.store_id == store_id,
            models.Transaction.created_at >= start,
            models.TransactionItem.product_id.isnot(None),
        )
        .group_by(models.TransactionItem.product_id, models.TransactionItem.product_name, func.date(models.Transaction.created_at))
        .all()
    )

    by_product = {}
    names = {}
    units = {}
    products = {p.id: p for p in db.query(models.Product).all()}
    for r in product_rows:
        by_product.setdefault(r.product_id, {})[r.day] = r.qty
        names[r.product_id] = r.product_name
        units[r.product_id] = products[r.product_id].unit if r.product_id in products else "个"

    inventories = {
        inv.product_id: inv.stock_quantity
        for inv in db.query(models.StoreInventory).filter(models.StoreInventory.store_id == store_id).all()
    }

    items = []
    for product_id, series in by_product.items():
        yesterday_qty = series.get(target_date_str, 0.0)
        if baseline_dates:
            avg_qty = sum(series.get(d, 0.0) for d in baseline_dates) / len(baseline_dates)
        else:
            avg_qty = 0.0

        if avg_qty > 0:
            change_pct = (yesterday_qty - avg_qty) / avg_qty * 100
        elif yesterday_qty > 0:
            change_pct = 100.0
        else:
            change_pct = 0.0

        if max(yesterday_qty, avg_qty) < 1:
            continue
        if abs(change_pct) < ITEM_CHANGE_THRESHOLD:
            continue

        items.append(schemas.DiagnosisItemOut(
            product_id=product_id,
            product_name=names.get(product_id, f"商品#{product_id}"),
            unit=units.get(product_id, "个"),
            yesterday_qty=round(yesterday_qty, 1),
            avg_qty=round(avg_qty, 1),
            change_pct=round(change_pct, 1),
            current_stock=inventories.get(product_id),
            direction="up" if change_pct >= 0 else "down",
        ))

    items.sort(key=lambda x: -abs(x.change_pct))
    items = items[:6]

    # ── narrative generation (rule-based) ───────────────────────────────────
    weekday_label = WEEKDAY_NAMES[target_weekday]
    parts = []
    if status == "normal":
        parts.append(
            f"{target_date_str}（{weekday_label}）销售总额为 ¥{target_total:.2f}，"
            f"较近{BASELINE_OCCURRENCES}周同期（{weekday_label}）平均水平 ¥{avg_total:.2f} 基本持平"
            f"（{'上升' if total_change_pct >= 0 else '下降'} {abs_change:.1f}%），整体经营状况正常。"
        )
    elif total_change_pct < 0:
        parts.append(
            f"{target_date_str}（{weekday_label}）销售总额为 ¥{target_total:.2f}，"
            f"较近{BASELINE_OCCURRENCES}周同期（{weekday_label}）平均水平 ¥{avg_total:.2f} "
            f"{'大幅' if status == 'alert' else '明显'}下降 {abs_change:.1f}%，需重点关注。"
        )
    else:
        parts.append(
            f"{target_date_str}（{weekday_label}）销售总额为 ¥{target_total:.2f}，"
            f"较近{BASELINE_OCCURRENCES}周同期（{weekday_label}）平均水平 ¥{avg_total:.2f} "
            f"{'大幅' if status == 'alert' else '明显'}上升 {abs_change:.1f}%，呈现良好增长态势。"
        )

    down_items = [i for i in items if i.direction == "down"]
    up_items = [i for i in items if i.direction == "up"]

    if down_items:
        names_str = "、".join(f"{i.product_name}（下降{abs(i.change_pct):.0f}%）" for i in down_items[:3])
        parts.append(f"销量下降较明显的商品包括：{names_str}。")
        stockout = [i for i in down_items if i.current_stock is not None and i.current_stock <= 0]
        if stockout:
            stockout_names = "、".join(i.product_name for i in stockout)
            parts.append(f"其中 {stockout_names} 当前库存为0，销量下降可能是由于缺货导致，建议优先补货。")
        else:
            parts.append("建议核查相关商品近期是否有促销活动结束、竞品冲击或陈列位置变化等情况。")

    if up_items:
        names_str = "、".join(f"{i.product_name}（上升{i.change_pct:.0f}%）" for i in up_items[:3])
        parts.append(f"销量上升较明显的商品包括：{names_str}，可能受促销活动或季节性需求拉动，建议关注库存避免断货。")

    if not items and status != "normal":
        parts.append("整体销售出现波动，但未发现单一商品的显著异动，可能与客流量整体变化有关，建议结合门店当日客流数据综合分析。")

    narrative = " ".join(parts)

    return schemas.DiagnosisOut(
        date=target_date_str,
        weekday=weekday_label,
        yesterday_total=round(target_total, 2),
        avg_total=round(avg_total, 2),
        total_change_pct=round(total_change_pct, 1),
        status=status,
        items=items,
        narrative=narrative,
    )
