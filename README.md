# Система аутентификации и авторизации

## Описание
Собственная система аутентификации и авторизации на FastAPI + PostgreSQL.

## Технологии
- FastAPI
- PostgreSQL
- SQLAlchemy (async)
- Alembic
- bcrypt
- Pydantic

## Установка и запуск

1. Клонировать репозиторий
2. Создать виртуальное окружение: `python -m venv venv`
3. Активировать: `venv\Scripts\activate` (Windows)
4. Установить зависимости: `pip install -r requirements.txt`
5. Создать базу данных PostgreSQL: `auth_db`
6. Настроить `.env` файл
7. Применить миграции: `alembic upgrade head`
8. Заполнить тестовые данные: `python -m app.init_data`
9. Запустить: `uvicorn app.main:app --reload`

## API Эндпоинты

### Аутентификация
- `POST /api/v1/auth/register` - регистрация
- `POST /api/v1/auth/login` - вход
- `POST /api/v1/auth/logout` - выход

### Пользователи
- `GET /api/v1/users/me` - профиль
- `PATCH /api/v1/users/me` - обновить профиль
- `DELETE /api/v1/users/me` - удалить (мягкое)

### Товары (Mock)
- `GET /api/v1/goods` - список
- `POST /api/v1/goods` - создать
- `GET /api/v1/goods/{id}` - получить
- `PATCH /api/v1/goods/{id}` - обновить
- `DELETE /api/v1/goods/{id}` - удалить

### Заказы (Mock)
- `GET /api/v1/orders` - список
- `POST /api/v1/orders` - создать
- `GET /api/v1/orders/{id}` - получить
- `PATCH /api/v1/orders/{id}` - обновить
- `DELETE /api/v1/orders/{id}` - удалить

### Администрирование (только admin)
- `GET /api/v1/admin/roles` - список ролей
- `POST /api/v1/admin/roles` - создать роль
- `DELETE /api/v1/admin/roles/{id}` - удалить роль
- `GET /api/v1/admin/elements` - список бизнес-элементов
- `POST /api/v1/admin/elements` - создать элемент
- `GET /api/v1/admin/access-rules` - список правил
- `POST /api/v1/admin/access-rules` - создать правило
- `PATCH /api/v1/admin/access-rules/{id}` - обновить правило
- `DELETE /api/v1/admin/access-rules/{id}` - удалить правило

## Система прав доступа

### Роли
- **admin** - полный доступ
- **manager** - управление товарами, просмотр заказов
- **user** - просмотр товаров, создание/просмотр своих заказов
- **guest** - только просмотр товаров

### Схема БД
- `users` - пользователи
- `roles` - роли
- `sessions` - сессии
- `business_elements` - ресурсы (goods, orders, users, access_rules)
- `access_rules` - правила доступа (read/create/update/delete + _all версии)
- `goods` - товары (с owner_id)
- `orders` - заказы (с owner_id)

### Принцип проверки прав
1. Пользователь идентифицируется по Cookie `session_id`
2. Сессия проверяется в БД
3. Для каждого действия проверяется правило в `access_rules`:
   - `*_all_permission` - доступ ко всем объектам
   - `*_permission` - доступ только к своим объектам (owner_id == user.id)

## Ответы об ошибках
- **401** - не аутентифицирован
- **403** - нет прав
- **400** - неверные данные
- **404** - не найдено