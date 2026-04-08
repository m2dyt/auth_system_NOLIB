from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.user import UserCreate, UserResponse, UserLogin, LoginResponse
from app.services.user import create_user, authenticate_user
from app.core.security import create_session, delete_session, delete_all_user_sessions
from app.dependencies.auth import get_current_active_user
from app.models.user import User
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Аутентификация"])

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Регистрация нового пользователя"
)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Регистрирует нового пользователя.
    
    - **email**: уникальный email
    - **full_name**: полное имя (фамилия, имя, отчество)
    - **password**: пароль (минимум 8 символов)
    - **password_confirm**: подтверждение пароля
    """
    user = await create_user(db, user_data)
    return user

@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Вход в систему"
)
async def login(
    response: Response,
    login_data: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """
    Вход в систему по email и паролю.
    Создаёт сессию и устанавливает Cookie session_id.
    """
    # Проверяем email и пароль
    user = await authenticate_user(db, login_data.email, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль"
        )
    
    # Создаём сессию
    session = await create_session(db, user.id)

    response.set_cookie(
        key="session_id",
        value=session.session_token,
        httponly=True,  # Недоступна из JavaScript
        max_age=settings.SESSION_EXPIRE_DAYS * 24 * 60 * 60,
        samesite="strict",
        secure=False  # True для HTTPS
    )

    return LoginResponse(
        message="Вход выполнен успешно",
        user=UserResponse.model_validate(user)
    )


@router.post(
    "/logout",
    summary="Выход из системы"
)

async def logout(
    response: Response,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    """
    Выход из системы.
    Удаляет текущую сессию и очищает Cookie.
    """
    session_token = request.cookies.get("session_id")
    
    if session_token:
        await delete_session(db, session_token)
    
    # Очищаем Cookie
    response.delete_cookie(
        key="session_id",
        httponly=True,
        samesite="strict"
    )
    
    return {"message": "Выход выполнен успешно"}

    
