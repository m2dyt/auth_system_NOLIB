from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, status
from app.models.goods import Goods
from app.schemas.goods import GoodsCreate, GoodsUpdate

async def get_goods(db: AsyncSession, goods_id: int) -> Goods | None:
    result = await db.execute(
        select(Goods).where(Goods.id == goods_id)
    )
    return result.scalar_one_or_none()

async def get_all_goods(db: AsyncSession, skip: int = 0, limit: int = 100):
    result = await db.execute(
        select(Goods).offset(skip).limit(limit)
    )
    return result.scalars().all()

async def create_goods(db: AsyncSession, goods_data: GoodsCreate, owner_id: int) -> Goods:
    goods = Goods(
        **goods_data.model_dump(),
        owner_id=owner_id
    )
    db.add(goods)
    await db.commit()
    await db.refresh(goods)
    return goods

async def update_goods(db: AsyncSession, goods: Goods, update_data: GoodsUpdate) -> Goods:
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(goods, field, value)
    await db.commit()
    await db.refresh(goods)
    return goods

async def delete_goods(db: AsyncSession, goods: Goods) -> None:
    await db.delete(goods)
    await db.commit()