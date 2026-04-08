from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from app.models.user import User
from app.models.role import Role
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import hash_password, verify_password

async def get_user_by_email(db: AsyncSession, email: str) -> User | None:
    result = await db.execute(
        select(User).where(User.email == email)
    )
    return result.scalar_one_or_none()

async def get_user_by_id(db: AsyncSession, user_id: int) -> User | None:
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    return result.scalar_one_or_none()

async def create_user(db: AsyncSession, user_data: UserCreate) -> User:
    existing_user = await get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким email уже существует"
        )
    
    hashed = hash_password(user_data.password)
    
    result = await db.execute(
        select(Role).where(Role.name == "user")
    )
    default_role = result.scalar_one_or_none()
    
    user = User(
        email=user_data.email,
        full_name=user_data.full_name,
        hashed_password=hashed,
        role_id=default_role.id if default_role else None
    )
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return user

async def authenticate_user(db: AsyncSession, email: str, password: str) -> User | None:
    """Проверяет email и пароль, возвращает пользователя или None."""
    user = await get_user_by_email(db, email)
    if not user:
        return None
    if not user.is_active:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

async def update_user(db: AsyncSession, user: User, update_data: UserUpdate) -> User:
    """Обновляет данные пользователя."""
    if update_data.email and update_data.email != user.email:
        # Проверяем, не занят ли новый email
        existing = await get_user_by_email(db, update_data.email)
        if existing and existing.id != user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Пользователь с таким email уже существует"
            )
        user.email = update_data.email
    
    if update_data.full_name:
        user.full_name = update_data.full_name
    
    await db.commit()
    await db.refresh(user)
    return user

async def soft_delete_user(db: AsyncSession, user: User) -> None:
    """Мягкое удаление пользователя."""
    user.is_active = False
    await db.commit()