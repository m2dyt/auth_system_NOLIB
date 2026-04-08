from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.schemas.orders import OrdersCreate, OrdersUpdate, OrdersResponse
from app.services import orders as orders_service
from app.dependencies.auth import get_current_active_user
from app.dependencies.permissions import check_permission
from app.models.user import User

router = APIRouter(prefix="/orders", tags=["Заказы"])


@router.get("/", response_model=List[OrdersResponse])
async def get_orders_list(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить список заказов."""
    await check_permission("orders", "read", current_user, db)
    return await orders_service.get_all_orders(db, skip, limit)


@router.post("/", response_model=OrdersResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrdersCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Создать новый заказ."""
    await check_permission("orders", "create", current_user, db)
    return await orders_service.create_order(db, order_data, current_user.id)


@router.get("/{order_id}", response_model=OrdersResponse)
async def get_order(
    order_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить заказ по ID."""
    order = await orders_service.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    
    await check_permission("orders", "read", current_user, db, order.owner_id)
    return order


@router.patch("/{order_id}", response_model=OrdersResponse)
async def update_order(
    order_id: int,
    order_update: OrdersUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Обновить заказ."""
    order = await orders_service.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    
    await check_permission("orders", "update", current_user, db, order.owner_id)
    return await orders_service.update_order(db, order, order_update)


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_order(
    order_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Удалить заказ."""
    order = await orders_service.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    
    await check_permission("orders", "delete", current_user, db, order.owner_id)
    await orders_service.delete_order(db, order)