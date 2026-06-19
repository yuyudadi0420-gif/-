"""Run once to populate demo user accounts (admin + one staff per retail store)."""
from auth import hash_password
from database import SessionLocal
from models import Store, User

db = SessionLocal()

if db.query(User).count() == 0:
    db.add(User(
        username="admin",
        hashed_password=hash_password("admin123"),
        full_name="总部管理员",
        role="admin",
        store_id=None,
    ))

    for store in db.query(Store).all():
        if not store.code:
            continue
        db.add(User(
            username=store.code.lower(),
            hashed_password=hash_password("123456"),
            full_name=f"{store.name}员工",
            role="staff",
            store_id=store.id,
        ))

    db.commit()
    print("用户种子数据导入完成！")
else:
    print("用户表已有数据，跳过种子导入。")

db.close()
