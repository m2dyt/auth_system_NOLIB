from fastapi import HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.user import User
from app.models.business_element import BusinessElement
from app.models.access_rule import AccessRule
from app.dependencies.auth import get_current_active_user


async def check_permission(
    element_name: str,
    action: str,  # "read", "create", "update", "delete"
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
    owner_id: int | None = None
) -> bool:
    """
    Проверяет, имеет ли пользователь право на выполнение действия над элементом.
    """
    # Администратор имеет полный доступ ко всему
    # Роль уже загружена через selectinload в get_current_user
    if current_user.role and current_user.role.name == "admin":
        return True
    
    # Получаем бизнес-элемент по названию
    element_result = await db.execute(
        select(BusinessElement).where(BusinessElement.name == element_name)
    )
    element = element_result.scalar_one_or_none()
    
    if not element:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Бизнес-элемент '{element_name}' не найден"
        )
    
    # Получаем правило доступа
    rule_result = await db.execute(
        select(AccessRule).where(
            AccessRule.role_id == current_user.role_id,
            AccessRule.element_id == element.id
        )
    )
    rule = rule_result.scalar_one_or_none()
    
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Нет правил доступа для '{element_name}'"
        )
    
    # Проверяем права
    if action == "read":
        if rule.read_all_permission:
            return True
        if rule.read_permission:
            if owner_id is None:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Нет прав на просмотр всех объектов"
                )
            if owner_id == current_user.id:
                return True
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет прав на чтение"
        )
    
    elif action == "create":
        if rule.create_permission:
            return True
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет прав на создание"
        )
    
    elif action == "update":
        if rule.update_all_permission:
            return True
        if rule.update_permission:
            if owner_id is None:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Нет прав на обновление чужих объектов"
                )
            if owner_id == current_user.id:
                return True
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет прав на обновление"
        )
    
    elif action == "delete":
        if rule.delete_all_permission:
            return True
        if rule.delete_permission:
            if owner_id is None:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Нет прав на удаление чужих объектов"
                )
            if owner_id == current_user.id:
                return True
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Нет прав на удаление"
        )
    
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Неизвестное действие: {action}"
        )