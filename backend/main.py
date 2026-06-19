from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import models
from database import engine
from routers import audit_logs, auth, categories, diagnosis, forecast, inventory, members, notifications, pricing, procurement, products, reports, stores, transactions, transfers

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="智慧零售交易系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(stores.router)
app.include_router(products.router)
app.include_router(inventory.router)
app.include_router(transactions.router)
app.include_router(reports.router)
app.include_router(transfers.router)
app.include_router(audit_logs.router)
app.include_router(notifications.router)
app.include_router(forecast.router)
app.include_router(procurement.router)
app.include_router(members.router)
app.include_router(pricing.router)
app.include_router(diagnosis.router)


@app.get("/")
def root():
    return {"message": "智慧零售交易系统 API", "docs": "/docs"}
