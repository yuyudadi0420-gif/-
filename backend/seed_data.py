"""Run once to populate the database with sample multi-store data."""
import random
import uuid
from datetime import datetime, timedelta

from sqlalchemy import create_engine

from auth import hash_password
from database import SessionLocal
from models import (
    Base,
    Category,
    Member,
    Product,
    Store,
    StoreInventory,
    Supplier,
    Transaction,
    TransactionItem,
    User,
)

engine = create_engine("sqlite:///./retail.db", connect_args={"check_same_thread": False})
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# ── Categories ──────────────────────────────────────────────────────────────
categories = [
    Category(name="饮料", description="各类饮品"),
    Category(name="零食", description="膨化食品、糖果"),
    Category(name="日用品", description="清洁、卫浴用品"),
    Category(name="粮油", description="粮食与食用油"),
    Category(name="乳制品", description="牛奶、奶酪等"),
]
db.add_all(categories)
db.flush()

# ── Stores ──────────────────────────────────────────────────────────────────
stores_data = [
    Store(name="北京旗舰店", code="BJ01", region="华北", address="北京市朝阳区建国路1号", store_type="store"),
    Store(name="上海浦东店", code="SH01", region="华东", address="上海市浦东新区世纪大道2号", store_type="store"),
    Store(name="广州天河店", code="GZ01", region="华南", address="广州市天河区天河路3号", store_type="store"),
    Store(name="成都春熙店", code="CD01", region="西南", address="成都市锦江区春熙路4号", store_type="store"),
    Store(name="武汉中央仓", code="WH01", region="华中", address="武汉市江汉区物流园5号", store_type="warehouse"),
]
db.add_all(stores_data)
db.flush()

# ── Products (national catalog, no per-store stock here) ─────────────────────
products_data = [
    Product(name="农夫山泉(550ml)", barcode="6921168593002", category_id=categories[0].id, price=2.0, cost=1.2, unit="瓶", shelf_life_days=540),
    Product(name="可口可乐(330ml)", barcode="6901230200035", category_id=categories[0].id, price=3.5, cost=2.0, unit="瓶", shelf_life_days=270),
    Product(name="红牛(250ml)", barcode="6901668002131", category_id=categories[0].id, price=6.0, cost=4.0, unit="罐", shelf_life_days=365),
    Product(name="乐事薯片(75g)", barcode="6924187800027", category_id=categories[1].id, price=7.5, cost=4.5, unit="袋", shelf_life_days=180),
    Product(name="奥利奥(266g)", barcode="7622210946430", category_id=categories[1].id, price=12.9, cost=8.0, unit="包", shelf_life_days=240),
    Product(name="好丽友派(210g)", barcode="6926895300084", category_id=categories[1].id, price=9.9, cost=6.0, unit="盒", shelf_life_days=180),
    Product(name="海飞丝洗发水(400ml)", barcode="6902130000050", category_id=categories[2].id, price=35.9, cost=22.0, unit="瓶"),
    Product(name="舒肤佳香皂(115g)", barcode="8001841100265", category_id=categories[2].id, price=5.5, cost=3.0, unit="块"),
    Product(name="金龙鱼大米(5kg)", barcode="6920459504048", category_id=categories[3].id, price=39.9, cost=28.0, unit="袋"),
    Product(name="鲁花花生油(5L)", barcode="6901918002007", category_id=categories[3].id, price=89.9, cost=65.0, unit="桶"),
    Product(name="蒙牛全脂牛奶(250ml*12)", barcode="6923644238998", category_id=categories[4].id, price=49.9, cost=35.0, unit="箱", shelf_life_days=180),
    Product(name="伊利纯牛奶(250ml)", barcode="6900741000305", category_id=categories[4].id, price=4.5, cost=2.8, unit="盒", shelf_life_days=30),
]
db.add_all(products_data)
db.flush()

# Index-aligned with products_data
base_min_stock = [30, 20, 15, 10, 10, 10, 5, 10, 5, 3, 5, 15]
base_stock = [60, 50, 20, 30, 25, 20, 15, 15, 12, 8, 15, 20]

# Deliberate cross-store imbalances to drive the smart transfer recommendations:
# index 2  = 红牛: 上海积压(无销量) / 广州紧缺
# index 11 = 伊利纯牛奶: 成都积压(无销量) / 北京紧缺
# index 7  = 舒肤佳香皂: 武汉中央仓积压(仓库不直接零售) / 广州紧缺
stock_overrides = {
    2: {"上海浦东店": 90, "广州天河店": 2},
    11: {"成都春熙店": 85, "北京旗舰店": 3},
    7: {"武汉中央仓": 120, "广州天河店": 2},
}

# Sales-velocity weight overrides used when generating transaction history below.
# weight 0 => never sold at that store (keeps surplus stock "slow-moving")
# weight > 1 => sells faster (drains stock, deepens the shortage)
velocity_overrides = {
    2: {"上海浦东店": 0, "广州天河店": 3},
    11: {"成都春熙店": 0, "北京旗舰店": 3},
    7: {"广州天河店": 3},
}

# Demo near-expiry / expired batches for the 效期管理 feature
expiry_overrides = {
    11: {"北京旗舰店": 3, "上海浦东店": -2},   # 伊利纯牛奶
    5: {"广州天河店": 10},                     # 好丽友派
    4: {"成都春熙店": 20},                     # 奥利奥
}

for store in stores_data:
    for idx, p in enumerate(products_data):
        stock = stock_overrides.get(idx, {}).get(store.name, base_stock[idx])
        expiry_days = expiry_overrides.get(idx, {}).get(store.name)
        expiry_date = datetime.now() + timedelta(days=expiry_days) if expiry_days is not None else None
        db.add(StoreInventory(store_id=store.id, product_id=p.id, stock_quantity=stock, min_stock=base_min_stock[idx], expiry_date=expiry_date))
db.flush()


# ── Helper: weighted sample without replacement ───────────────────────────────
def weighted_sample(items_with_weights, k):
    pool = [iw for iw in items_with_weights if iw[1] > 0]
    result = []
    for _ in range(min(k, len(pool))):
        total = sum(w for _, w in pool)
        r = random.uniform(0, total)
        upto = 0
        for i, (item, w) in enumerate(pool):
            upto += w
            if upto >= r:
                result.append(item)
                pool.pop(i)
                break
    return result


# ── Transactions: 30 days of sales history per retail store ──────────────────
random.seed(42)
payment_methods = ["现金", "微信", "支付宝", "银行卡"]
cashiers = ["小李", "小王", "小张", "小陈"]

retail_stores = [s for s in stores_data if s.store_type == "store"]

for store in retail_stores:
    weights = [velocity_overrides.get(idx, {}).get(store.name, 1) for idx in range(len(products_data))]
    items_with_weights = list(zip(products_data, weights))

    for day_offset in range(30):
        txn_date = datetime.now() - timedelta(days=29 - day_offset)
        num_txns = random.randint(5, 20)
        for _ in range(num_txns):
            num_items = random.randint(1, 4)
            chosen = weighted_sample(items_with_weights, num_items)
            if not chosen:
                continue
            items = []
            for p in chosen:
                qty = random.randint(1, 3)
                items.append(TransactionItem(
                    product_id=p.id,
                    product_name=p.name,
                    quantity=qty,
                    unit_price=p.price,
                    subtotal=qty * p.price,
                ))
            subtotal = sum(i.subtotal for i in items)
            discount = random.choice([0, 0, 0, 1, 2, 5])
            total = max(0, subtotal - discount)
            txn_no = f"TXN{txn_date.strftime('%Y%m%d')}{store.id}{str(uuid.uuid4().int)[:6]}"
            txn = Transaction(
                store_id=store.id,
                transaction_no=txn_no,
                subtotal=subtotal,
                discount_amount=discount,
                total_amount=total,
                payment_method=random.choice(payment_methods),
                cashier=random.choice(cashiers),
                created_at=txn_date,
            )
            db.add(txn)
            db.flush()
            for item in items:
                item.transaction_id = txn.id
                db.add(item)

# ── Demo user accounts ─────────────────────────────────────────────────────
db.add(User(
    username="admin",
    hashed_password=hash_password("admin123"),
    full_name="总部管理员",
    role="admin",
    store_id=None,
))
for store in stores_data:
    if not store.code:
        continue
    db.add(User(
        username=store.code.lower(),
        hashed_password=hash_password("123456"),
        full_name=f"{store.name}员工",
        role="staff",
        store_id=store.id,
    ))

# ── Suppliers ────────────────────────────────────────────────────────────────
suppliers_data = [
    Supplier(name="农夫山泉华南分销", contact="王经理", phone="13800001111", address="广州市白云区"),
    Supplier(name="可口可乐中国", contact="李经理", phone="13800002222", address="上海市闵行区"),
    Supplier(name="百事食品", contact="张经理", phone="13800003333", address="成都市高新区"),
    Supplier(name="蒙牛乳业", contact="赵经理", phone="13800004444", address="北京市朝阳区"),
    Supplier(name="联合利华日化", contact="陈经理", phone="13800005555", address="武汉市江汉区"),
]
for s in suppliers_data:
    db.add(s)

# ── Members ──────────────────────────────────────────────────────────────────
members_data = [
    Member(phone="13912345678", name="张伟", points=320, total_spent=320),
    Member(phone="13823456789", name="李娜", points=156, total_spent=156),
    Member(phone="13734567890", name="王芳", points=890, total_spent=890),
]
for m in members_data:
    db.add(m)

db.commit()
db.close()
print("示例数据导入完成！")
