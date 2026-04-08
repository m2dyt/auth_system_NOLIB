from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.core.database import get_db
from app.schemas.goods import GoodsCreate, GoodsUpdate, GoodsResponse
from app.services import goods as goods_service
from app.dependencies.auth import get_current_active_user
from app.dependencies.permissions import check_permission
from app.models.user import User

router = APIRouter(prefix="/goods", tags=["Товары"])


@router.get("/", response_model=List[GoodsResponse])
async def get_goods_list(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить список товаров."""
    # Проверяем права на чтение
    await check_permission("goods", "read", current_user, db)
    return await goods_service.get_all_goods(db, skip, limit)


@router.post("/", response_model=GoodsResponse, status_code=status.HTTP_201_CREATED)
async def create_goods(
    goods_data: GoodsCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Создать новый товар."""
    await check_permission("goods", "create", current_user, db)
    return await goods_service.create_goods(db, goods_data, current_user.id)


@router.get("/{goods_id}", response_model=GoodsResponse)
async def get_goods(
    goods_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить товар по ID."""
    goods = await goods_service.get_goods(db, goods_id)
    if not goods:
        raise HTTPException(status_code=404, detail="Товар не найден")
    
    await check_permission("goods", "read", current_user, db, goods.owner_id)
    return goods


@router.patch("/{goods_id}", response_model=GoodsResponse)
async def update_goods(
    goods_id: int,
    goods_update: GoodsUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Обновить товар."""
    goods = await goods_service.get_goods(db, goods_id)
    if not goods:
        raise HTTPException(status_code=404, detail="Товар не найден")
    
    await check_permission("goods", "update", current_user, db, goods.owner_id)
    return await goods_service.update_goods(db, goods, goods_update)


@router.delete("/{goods_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_goods(
    goods_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Удалить товар."""
    goods = await goods_service.get_goods(db, goods_id)
    if not goods:
        raise HTTPException(status_code=404, detail="Товар не найден")
    
    await check_permission("goods", "delete", current_user, db, goods.owner_id)
    await goods_service.delete_goods(db, goods)