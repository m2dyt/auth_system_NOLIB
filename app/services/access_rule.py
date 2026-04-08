from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from fastapi import HTTPException, status
from app.models.access_rule import AccessRule
from app.schemas.access_rule import AccessRuleCreate, AccessRuleUpdate

async def get_all_rules(db: AsyncSession):
    result = await db.execute(select(AccessRule))
    return result.scalars().all()

async def get_rule_by_id(db: AsyncSession, rule_id: int) -> AccessRule | None:
    result = await db.execute(select(AccessRule).where(AccessRule.id == rule_id))
    return result.scalar_one_or_none()

async def get_rule_by_role_and_element(
    db: AsyncSession, role_id: int, element_id: int
) -> AccessRule | None:
    result = await db.execute(
        select(AccessRule).where(
            AccessRule.role_id == role_id,
            AccessRule.element_id == element_id
        )
    )
    return result.scalar_one_or_none()

async def create_or_update_rule(
    db: AsyncSession, rule_data: AccessRuleCreate
) -> AccessRule:
    # Проверяем, существует ли уже правило
    existing = await get_rule_by_role_and_element(
        db, rule_data.role_id, rule_data.element_id
    )
    
    if existing:
        # Обновляем существующее правило
        for field, value in rule_data.model_dump().items():
            setattr(existing, field, value)
        await db.commit()
        await db.refresh(existing)
        return existing
    else:
        # Создаём новое правило
        rule = AccessRule(**rule_data.model_dump())
        db.add(rule)
        await db.commit()
        await db.refresh(rule)
        return rule

async def update_rule(
    db: AsyncSession, rule: AccessRule, update_data: AccessRuleUpdate
) -> AccessRule:
    for field, value in update_data.model_dump(exclude_unset=True).items():
        setattr(rule, field, value)
    await db.commit()
    await db.refresh(rule)
    return rule

async def delete_rule(db: AsyncSession, rule_id: int) -> None:
    await db.execute(delete(AccessRule).where(AccessRule.id == rule_id))
    await db.commit()