from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


# ── Category ──────────────────────────────────────────────────────────────────

class CategoryBase(BaseModel):
    name: str
    description: Optional[str] = ""


class CategoryCreate(CategoryBase):
    pass


class CategoryOut(CategoryBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Store ─────────────────────────────────────────────────────────────────────

class StoreBase(BaseModel):
    name: str
    code: Optional[str] = None
    region: Optional[str] = ""
    address: Optional[str] = ""
    store_type: Optional[str] = "store"


class StoreCreate(StoreBase):
    pass


class StoreOut(StoreBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Product ───────────────────────────────────────────────────────────────────

class ProductBase(BaseModel):
    name: str
    barcode: Optional[str] = None
    category_id: Optional[int] = None
    price: float
    cost: Optional[float] = 0.0
    unit: Optional[str] = "个"
    description: Optional[str] = ""
    is_active: Optional[bool] = True
    shelf_life_days: Optional[int] = None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    barcode: Optional[str] = None
    category_id: Optional[int] = None
    price: Optional[float] = None
    cost: Optional[float] = None
    unit: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    shelf_life_days: Optional[int] = None


class ProductOut(ProductBase):
    id: int
    created_at: datetime
    category: Optional[CategoryOut] = None

    model_config = {"from_attributes": True}


# ── Inventory ─────────────────────────────────────────────────────────────────

class StockAdjustRequest(BaseModel):
    store_id: int
    product_id: int
    quantity: float           # positive = add, negative = reduce
    movement_type: str        # "in", "out", "adjust"
    note: Optional[str] = ""


class StoreInventoryOut(BaseModel):
    id: int
    store_id: int
    product_id: int
    stock_quantity: float
    min_stock: float
    expiry_date: Optional[datetime] = None
    product: Optional[ProductOut] = None
    store: Optional[StoreOut] = None

    model_config = {"from_attributes": True}


class StockMovementOut(BaseModel):
    id: int
    store_id: Optional[int]
    product_id: int
    movement_type: str
    quantity: float
    note: str
    created_at: datetime
    product: Optional[ProductOut] = None
    store: Optional[StoreOut] = None

    model_config = {"from_attributes": True}


# ── Member ────────────────────────────────────────────────────────────────────

class MemberBase(BaseModel):
    phone: str
    name: Optional[str] = ""


class MemberCreate(MemberBase):
    pass


class MemberOut(MemberBase):
    id: int
    points: float
    total_spent: float
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Transaction ───────────────────────────────────────────────────────────────

class TransactionItemCreate(BaseModel):
    product_id: Optional[int] = None
    product_name: str
    quantity: float
    unit_price: float


class TransactionCreate(BaseModel):
    store_id: int
    member_id: Optional[int] = None
    discount_amount: Optional[float] = 0.0
    payment_method: Optional[str] = "现金"
    cashier: Optional[str] = "收银员"
    note: Optional[str] = ""
    items: List[TransactionItemCreate]


class TransactionItemOut(BaseModel):
    id: int
    product_id: Optional[int]
    product_name: str
    quantity: float
    unit_price: float
    subtotal: float

    model_config = {"from_attributes": True}


class TransactionOut(BaseModel):
    id: int
    store_id: Optional[int]
    member_id: Optional[int] = None
    transaction_no: str
    subtotal: float
    discount_amount: float
    total_amount: float
    points_earned: float = 0.0
    payment_method: str
    cashier: str
    note: str
    created_at: datetime
    items: List[TransactionItemOut] = []
    store: Optional[StoreOut] = None
    member: Optional[MemberOut] = None

    model_config = {"from_attributes": True}


# ── Pricing ───────────────────────────────────────────────────────────────────

class PricingSuggestionOut(BaseModel):
    product_id: int
    product_name: str
    unit: str
    category_name: Optional[str] = None
    current_price: float
    current_stock: float
    expiry_date: Optional[datetime] = None
    days_left: Optional[int] = None
    reason: str
    suggested_discount_pct: int
    suggested_price: float


# ── Diagnosis ─────────────────────────────────────────────────────────────────

class DiagnosisItemOut(BaseModel):
    product_id: int
    product_name: str
    unit: str
    yesterday_qty: float
    avg_qty: float
    change_pct: float
    current_stock: Optional[float] = None
    direction: str  # up | down


class DiagnosisOut(BaseModel):
    date: str
    weekday: str
    yesterday_total: float
    avg_total: float
    total_change_pct: float
    status: str  # normal | warning | alert
    items: List[DiagnosisItemOut]
    narrative: str


# ── Forecast ──────────────────────────────────────────────────────────────────

class ForecastItemOut(BaseModel):
    product_id: int
    product_name: str
    unit: str
    category_name: Optional[str] = None
    recent_avg_daily: float
    trend_pct: float
    predicted_demand_7d: float
    current_stock: float
    days_of_stock_left: Optional[float] = None
    suggested_restock_qty: float
    urgency: str  # high | medium | low


class ForecastOut(BaseModel):
    items: List[ForecastItemOut]
    history: List[dict]
    projection: List[dict]
    trend_pct: float


# ── Auth / Users ──────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    username: str
    password: str


class UserCreate(BaseModel):
    username: str
    password: str
    full_name: Optional[str] = ""
    role: str = "staff"  # "admin" | "staff"
    store_id: Optional[int] = None


class UserOut(BaseModel):
    id: int
    username: str
    full_name: str
    role: str
    store_id: Optional[int] = None
    is_active: bool
    created_at: datetime
    store: Optional[StoreOut] = None

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class NotificationOut(BaseModel):
    type: str
    level: str  # info | warning | danger
    title: str
    message: str
    link: Optional[str] = None


class AuditLogOut(BaseModel):
    id: int
    user_id: Optional[int] = None
    username: str
    action: str
    resource_type: str
    resource_id: Optional[int] = None
    detail: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Procurement ───────────────────────────────────────────────────────────────

class SupplierBase(BaseModel):
    name: str
    contact: Optional[str] = ""
    phone: Optional[str] = ""
    address: Optional[str] = ""
    note: Optional[str] = ""


class SupplierCreate(SupplierBase):
    pass


class SupplierOut(SupplierBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class PurchaseOrderItemCreate(BaseModel):
    product_id: int
    quantity: float
    unit_cost: Optional[float] = 0.0


class PurchaseOrderItemOut(BaseModel):
    id: int
    product_id: int
    quantity: float
    unit_cost: float
    product: Optional[ProductOut] = None

    model_config = {"from_attributes": True}


class PurchaseOrderCreate(BaseModel):
    supplier_id: int
    store_id: int
    note: Optional[str] = ""
    items: List[PurchaseOrderItemCreate]


class PurchaseOrderStatusUpdate(BaseModel):
    status: str  # ordered | received | cancelled


class PurchaseOrderOut(BaseModel):
    id: int
    order_no: str
    supplier_id: int
    store_id: int
    status: str
    note: str
    created_at: datetime
    received_at: Optional[datetime] = None
    items: List[PurchaseOrderItemOut] = []
    supplier: Optional[SupplierOut] = None
    store: Optional[StoreOut] = None

    model_config = {"from_attributes": True}


# ── Transfers ─────────────────────────────────────────────────────────────────

class TransferRecommendationOut(BaseModel):
    product_id: int
    product_name: str
    unit: str
    from_store_id: int
    from_store_name: str
    to_store_id: int
    to_store_name: str
    quantity: float
    reason: str


class StockTransferCreate(BaseModel):
    product_id: int
    from_store_id: int
    to_store_id: int
    quantity: float
    note: Optional[str] = ""


class StockTransferStatusUpdate(BaseModel):
    status: str  # approved | completed | cancelled


class StockTransferOut(BaseModel):
    id: int
    product_id: int
    from_store_id: int
    to_store_id: int
    quantity: float
    status: str
    note: str
    created_at: datetime
    completed_at: Optional[datetime] = None
    product: Optional[ProductOut] = None
    from_store: Optional[StoreOut] = None
    to_store: Optional[StoreOut] = None

    model_config = {"from_attributes": True}
