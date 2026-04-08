from fastapi import FastAPI
from app.api.v1 import auth_router, users_router, goods_router, orders_router, admin_router

app = FastAPI(
    title="Auth System",
    description="Система аутентификации и авторизации",
    version="1.0.0"
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(goods_router, prefix="/api/v1")
app.include_router(orders_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "Auth System API", "docs": "/docs"}

@app.get("/health")
async def health():
    return {"status": "ok"}