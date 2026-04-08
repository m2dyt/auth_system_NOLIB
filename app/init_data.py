"""
Скрипт для начального наполнения базы данных тестовыми данными.
Запускать из корня проекта: python -m app.init_data
"""
from app.core.database import SessionLocal, sync_engine, Base
from app.models.role import Role
from app.models.business_element import BusinessElement

def init_roles():
    """Создаёт базовые роли."""
    db = SessionLocal()
    try:
        roles = ["admin", "manager", "user", "guest"]
        for role_name in roles:
            role = db.query(Role).filter(Role.name == role_name).first()
            if not role:
                db.add(Role(name=role_name))
        db.commit()
        print("Роли созданы")
    finally:
        db.close()

def init_business_elements():
    """Создаёт бизнес-элементы (ресурсы)."""
    db = SessionLocal()
    try:
        elements = ["users", "goods", "shops", "orders", "access_rules"]
        for element_name in elements:
            element = db.query(BusinessElement).filter(
                BusinessElement.name == element_name
            ).first()
            if not element:
                db.add(BusinessElement(name=element_name))
        db.commit()
        print("Бизнес-элементы созданы")
    finally:
        db.close()

def init_access_rules():
    """Создаёт правила доступа для ролей."""
    db = SessionLocal()
    try:
        # Получаем все роли и элементы
        roles = db.query(Role).all()
        elements = db.query(BusinessElement).all()
        
        # Словарь прав для каждой роли
        # Формат: роль -> элемент -> права
        # В permissions_map добавляем goods и orders
        permissions_map = {
            "admin": {
                "users": {"all": True},
                "goods": {"all": True},
                "shops": {"all": True},
                "orders": {"all": True},
                "access_rules": {"all": True},
            },
            "manager": {
                "users": {"read_all": True},
                "goods": {"read_all": True, "create": True, "update_all": True, "delete_all": True},
                "shops": {"read_all": True},
                "orders": {"read_all": True, "update_all": True},
            },
            "user": {
                "goods": {"read_all": True},
                "shops": {"read_all": True},
                "orders": {"create": True, "read": True, "update": True},
            },
            "guest": {
                "goods": {"read_all": True},
                "shops": {"read_all": True},
            }
        }
        
        # Импортируем здесь, чтобы избежать циклических импортов
        from app.models.access_rule import AccessRule
        
        for role in roles:
            for element in elements:
                perms = permissions_map.get(role.name, {}).get(element.name, {})
                
                # Проверяем, существует ли уже правило
                existing = db.query(AccessRule).filter(
                    AccessRule.role_id == role.id,
                    AccessRule.element_id == element.id
                ).first()
                
                if existing:
                    continue
                
                # Создаём новое правило
                rule = AccessRule(
                    role_id=role.id,
                    element_id=element.id,
                    read_permission=perms.get("read", False),
                    read_all_permission=perms.get("read_all", perms.get("all", False)),
                    create_permission=perms.get("create", perms.get("all", False)),
                    update_permission=perms.get("update", False),
                    update_all_permission=perms.get("update_all", perms.get("all", False)),
                    delete_permission=perms.get("delete", False),
                    delete_all_permission=perms.get("delete_all", perms.get("all", False)),
                )
                db.add(rule)
        
        db.commit()
        print("Правила доступа созданы")
    finally:
        db.close()

    

def main():
    """Запуск инициализации данных."""
    # Создаём таблицы (если ещё не созданы)
    Base.metadata.create_all(bind=sync_engine)
    print("🔄 Инициализация данных...")
    
    init_roles()
    init_business_elements()
    init_access_rules()
    
    print("Инициализация завершена!")

if __name__ == "__main__":
    main()