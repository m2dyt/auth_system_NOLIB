import bcrypt
import secrets
from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.session import Session as SessionModel
from app.core.config import settings
from sqlalchemy import select, delete

def hash_password(password: str) -> str:
    """Хеширует пароль с помощью bcrypt."""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяет, соответствует ли пароль хешу."""
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )

def generate_session_token() -> str:
    """Генерирует случайный токен для сессии."""
    return secrets.token_urlsafe(32)

async def create_session(db: AsyncSession, user_id: int) -> SessionModel:
    """Создаёт новую сессию для пользователя."""
    token = generate_session_token()
    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.SESSION_EXPIRE_DAYS)
    
    session = SessionModel(
        user_id=user_id,
        session_token=token,
        expires_at=expires_at
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session

async def delete_session(db: AsyncSession, session_token: str) -> None:
    """Удаляет сессию по токену."""
    await db.execute(
        delete(SessionModel).where(SessionModel.session_token == session_token)
    )
    await db.commit()

async def delete_all_user_sessions(db: AsyncSession, user_id: int) -> None:
    """Удаляет все сессии пользователя."""
    await db.execute(
        delete(SessionModel).where(SessionModel.user_id == user_id)
    )
    await db.commit()
