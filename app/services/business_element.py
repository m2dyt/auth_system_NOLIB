from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from fastapi import HTTPException, status
from app.models.business_element import BusinessElement
from app.schemas.business_element import BusinessElementCreate

async def get_all_elements(db: AsyncSession):
    result = await db.execute(select(BusinessElement))
    return result.scalars().all()

async def get_element_by_id(db: AsyncSession, element_id: int) -> BusinessElement | None:
    result = await db.execute(
        select(BusinessElement).where(BusinessElement.id == element_id)
    )
    return result.scalar_one_or_none()

async def get_element_by_name(db: AsyncSession, name: str) -> BusinessElement | None:
    result = await db.execute(
        select(BusinessElement).where(BusinessElement.name == name)
    )
    return result.scalar_one_or_none()

async def create_element(db: AsyncSession, element_data: BusinessElementCreate) -> BusinessElement:
    existing = await get_element_by_name(db, element_data.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Элемент '{element_data.name}' уже существует"
        )
    
    element = BusinessElement(**element_data.model_dump())
    db.add(element)
    await db.commit()
    await db.refresh(element)
    return element

async def delete_element(db: AsyncSession, element_id: int) -> None:
    await db.execute(delete(BusinessElement).where(BusinessElement.id == element_id))
    await db.commit()