"""One-off: backfill shelf_life_days on products and seed a few near-expiry inventory batches for demo."""
from datetime import datetime, timedelta

from database import SessionLocal
from models import Product, StoreInventory, Store

db = SessionLocal()

shelf_life = {
    "农夫山泉(550ml)": 540,
    "可口可乐(330ml)": 270,
    "红牛(250ml)": 365,
    "乐事薯片(75g)": 180,
    "奥利奥(266g)": 240,
    "好丽友派(210g)": 180,
    "蒙牛全脂牛奶(250ml*12)": 180,
    "伊利纯牛奶(250ml)": 30,
}

for name, days in shelf_life.items():
    p = db.query(Product).filter(Product.name == name).first()
    if p:
        p.shelf_life_days = days

db.flush()

# Seed a few demo expiry dates so the 效期管理 tab has visible data
demo_expiry = [
    ("伊利纯牛奶(250ml)", "北京旗舰店", 3),     # 即将临期
    ("伊利纯牛奶(250ml)", "上海浦东店", -2),    # 已过期
    ("好丽友派(210g)", "广州天河店", 10),       # 临期
    ("奥利奥(266g)", "成都春熙店", 20),         # 临期
]

for product_name, store_name, days_offset in demo_expiry:
    p = db.query(Product).filter(Product.name == product_name).first()
    s = db.query(Store).filter(Store.name == store_name).first()
    if not p or not s:
        continue
    inv = db.query(StoreInventory).filter(StoreInventory.product_id == p.id, StoreInventory.store_id == s.id).first()
    if inv:
        inv.expiry_date = datetime.now() + timedelta(days=days_offset)

db.commit()
db.close()
print("效期数据已更新")
