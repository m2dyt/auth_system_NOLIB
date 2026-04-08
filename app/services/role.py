from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from fastapi import HTTPException, status
from app.models.role import Role
from app.schemas.role import RoleCreate

async def get_all_roles(db: AsyncSession):
    result = await db.execute(select(Role))
    return result.scalars().all()

async def get_role_by_id(db: AsyncSession, role_id: int) -> Role | None:
    result = await db.execute(select(Role).where(Role.id == role_id))
    return result.scalar_one_or_none()

async def get_role_by_name(db: AsyncSession, name: str) -> Role | None:
    result = await db.execute(select(Role).where(Role.name == name))
    return result.scalar_one_or_none()

async def create_role(db: AsyncSession, role_data: RoleCreate) -> Role:
    existing = await get_role_by_name(db, role_data.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Роль '{role_data.name}' уже существует"
        )
    
    role = Role(**role_data.model_dump())
    db.add(role)
    await db.commit()
    await db.refresh(role)
    return role

async def delete_role(db: AsyncSession, role_id: int) -> None:
    # Проверяем, есть ли пользователи с этой ролью
    from app.models.user import User
    result = await db.execute(
        select(User).where(User.role_id == role_id).limit(1)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя удалить роль, так как есть пользователи с этой ролью"
        )
    
    await db.execute(delete(Role).where(Role.id == role_id))
    await db.commit()