from app.api.v1.auth import router as auth_router
from app.api.v1.users import router as users_router
from app.api.v1.goods import router as goods_router
from app.api.v1.orders import router as orders_router
from app.api.v1.admin import router as admin_router

__all__ = ["auth_router", "users_router", "goods_router", "orders_router", "admin_router"]