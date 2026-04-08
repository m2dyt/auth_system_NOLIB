from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.user import UserResponse, UserUpdate
from app.services.user import update_user, soft_delete_user
from app.dependencies.auth import get_current_active_user
from app.models.user import User
from app.core.security import delete_all_user_sessions

router = APIRouter(prefix="/users", tags=["Пользователи"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Получить данные текущего пользователя"
)
async def get_me(current_user: User = Depends(get_current_active_user)):
    """Возвращает данные аутентифицированного пользователя."""
    return current_user


@router.patch(
    "/me",
    response_model=UserResponse,
    summary="Обновить профиль"
)
async def update_me(
    update_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Обновляет данные текущего пользователя."""
    updated_user = await update_user(db, current_user, update_data)
    return updated_user


@router.delete(
    "/me",
    summary="Удалить аккаунт (мягкое удаление)"
)
async def delete_me(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Мягкое удаление аккаунта.
    Пользователь становится неактивным, все сессии удаляются.
    """
    # Удаляем все сессии пользователя
    await delete_all_user_sessions(db, current_user.id)
    
    # Мягкое удаление
    await soft_delete_user(db, current_user)
    
    return {"message": "Аккаунт успешно удалён"}