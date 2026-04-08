from datetime import datetime, timezone
from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.user import User
from app.models.session import Session as SessionModel

async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> User:
    """
    Зависимость для получения текущего аутентифицированного пользователя.
    Извлекает session_id из Cookie, проверяет сессию в БД.
    """
    session_token = request.cookies.get("session_id")
    
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Не аутентифицирован"
        )
    
    # Ищем сессию по токену и ЗАРАНЕЕ загружаем пользователя с его ролью
    result = await db.execute(
        select(SessionModel)
        .where(SessionModel.session_token == session_token)
        .options(
            selectinload(SessionModel.user).selectinload(User.role)
        )
    )
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Сессия не найдена"
        )
    
    if session.expires_at < datetime.now(timezone.utc):
        await db.delete(session)
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Сессия истекла"
        )
    
    if not session.user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Пользователь не активен"
        )
    
    return session.user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    return current_user