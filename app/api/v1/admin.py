from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.database import get_db
from app.dependencies.auth import get_current_active_user
from app.dependencies.permissions import check_permission
from app.models.user import User

from app.schemas.role import RoleCreate, RoleResponse
from app.schemas.business_element import BusinessElementCreate, BusinessElementResponse
from app.schemas.access_rule import (
    AccessRuleCreate, AccessRuleUpdate, AccessRuleResponse
)

from app.services import role as role_service
from app.services import business_element as element_service
from app.services import access_rule as rule_service

router = APIRouter(prefix="/admin", tags=["Администрирование"])


#  Роли 

@router.get("/roles", response_model=List[RoleResponse])
async def get_roles(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить список всех ролей (только для администратора)."""
    await check_permission("access_rules", "read", current_user, db)
    return await role_service.get_all_roles(db)


@router.post("/roles", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
async def create_role(
    role_data: RoleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Создать новую роль (только для администратора)."""
    await check_permission("access_rules", "create", current_user, db)
    return await role_service.create_role(db, role_data)


@router.delete("/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(
    role_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Удалить роль (только для администратора)."""
    await check_permission("access_rules", "delete", current_user, db)
    await role_service.delete_role(db, role_id)


# Бизнес-элементы 

@router.get("/elements", response_model=List[BusinessElementResponse])
async def get_elements(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить список всех бизнес-элементов (только для администратора)."""
    await check_permission("access_rules", "read", current_user, db)
    return await element_service.get_all_elements(db)


@router.post("/elements", response_model=BusinessElementResponse, status_code=status.HTTP_201_CREATED)
async def create_element(
    element_data: BusinessElementCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Создать новый бизнес-элемент (только для администратора)."""
    await check_permission("access_rules", "create", current_user, db)
    return await element_service.create_element(db, element_data)


@router.delete("/elements/{element_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_element(
    element_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Удалить бизнес-элемент (только для администратора)."""
    await check_permission("access_rules", "delete", current_user, db)
    await element_service.delete_element(db, element_id)


#  Правила доступа 

@router.get("/access-rules", response_model=List[AccessRuleResponse])
async def get_access_rules(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Получить список всех правил доступа (только для администратора)."""
    await check_permission("access_rules", "read", current_user, db)
    return await rule_service.get_all_rules(db)


@router.post("/access-rules", response_model=AccessRuleResponse, status_code=status.HTTP_201_CREATED)
async def create_access_rule(
    rule_data: AccessRuleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Создать или обновить правило доступа (только для администратора).
    Если правило для данной роли и элемента уже существует, оно будет обновлено.
    """
    await check_permission("access_rules", "create", current_user, db)
    return await rule_service.create_or_update_rule(db, rule_data)


@router.patch("/access-rules/{rule_id}", response_model=AccessRuleResponse)
async def update_access_rule(
    rule_id: int,
    rule_update: AccessRuleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Обновить правило доступа (только для администратора)."""
    await check_permission("access_rules", "update", current_user, db)
    
    rule = await rule_service.get_rule_by_id(db, rule_id)
    if not rule:
        raise HTTPException(status_code=404, detail="Правило не найдено")
    
    return await rule_service.update_rule(db, rule, rule_update)


@router.delete("/access-rules/{rule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_access_rule(
    rule_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Удалить правило доступа (только для администратора)."""
    await check_permission("access_rules", "delete", current_user, db)
    await rule_service.delete_rule(db, rule_id)