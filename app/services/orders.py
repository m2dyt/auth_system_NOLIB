from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from app.models.orders import Orders
from app.schemas.orders import OrdersCreate, OrdersUpdate

async def get_order(db: AsyncSession, order_id: int) -> Orders | None:
    result = await db.execute(
        select(Orders).where(Orders.id == order_id)
    )
    return result.scalar_one_or_none()

async def get_all_orders(db: AsyncSession, skip: int = 0, limit: int = 100):
    result = await db.execute(
        select(Orders).offset(skip).limit(limit)
    )
    return result.scalars().all()

async def create_order(db: AsyncSession, order_data: OrdersCreate, owner_id: int) -> Orders:
    # Вычисляем общую сумму
    total = sum(item.price * item.quantity for item in order_data.items)
    
    order = Orders(
        total_amount=total,
        owner_id=owner_id
    )
    db.add(order)
    await db.commit()
    await db.refresh(order)
    return order

async def update_order(db: AsyncSession, order: Orders, update_data: OrdersUpdate) -> Orders:
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(order, field, value)
    await db.commit()
    await db.refresh(order)
    return order

async def delete_order(db: AsyncSession, order: Orders) -> None:
    await db.delete(order)
    await db.commit()