# Auth Service

backend-сервис на FastAPI с собственной системой аутентификации и авторизации.

Проект показывает две разные задачи:

- аутентификация: определить пользователя по email, паролю и JWT-токену;
- авторизация: проверить, какие действия пользователь может выполнять с ресурсом.

## Запуск через Docker

```bash
docker compose up --build
```

Swagger UI: `http://localhost:8000/api/docs`.

## Локальный запуск

Нужен PostgreSQL и переименовать `.env.example` в `.env`.

```bash
pip install -r requirements.txt
python main.py
```

В `main.py` приложение запускается через `uvicorn` на порту `8000`.

## Тестовые пользователи

После старта создаются тестовые данные:

| Роль | Email | Пароль |
| --- | --- | --- |
| admin | admin@example.com | string |
| manager | manager@example.com | string |
| user | user@example.com | string |

## Endpoints

### Auth

- `POST /auth/register` - регистрация пользователя.
- `POST /auth/login` - вход в систему.
- `POST /auth/logout` - выход из системы и отзыв токена.

Login возвращает JWT-токен в заголовке ответа:

```text
Authorization: Bearer {token}
```

В следующих запросах этот токен нужно передавать так же:

```text
Authorization: Bearer {token}
```

### Users

- `GET /users/me` - получить свой профиль.
- `PATCH /users/me` - обновить свой профиль.
- `DELETE /users/me` - мягко удалить аккаунт.


### Access Rules

Доступно только пользователю с ролью `admin`.

- `GET /access-rules` - список правил.
- `GET /access-rules/{rule_id}` - одно правило.
- `PATCH /access-rules/{rule_id}` - изменить правило.

### Business

Это mock-endpoints для вымышленных заказов.

- `GET /business/orders`
- `GET /business/orders/{order_id}`
- `POST /business/orders`
- `PATCH /business/orders/{order_id}`
- `DELETE /business/orders/{order_id}`

## Схема авторизации

В БД есть таблицы:

- `users` - пользователи;
- `roles` - роли пользователей;
- `business_elements` - ресурсы приложения;
- `access_rules` - правила доступа роли к ресурсу;
- `revoked_tokens` - отозванные JWT-токены.

Правило доступа связывает роль и ресурс.

Поля прав:

- `read_permission` - читать свои объекты;
- `read_all_permission` - читать все объекты;
- `create_permission` - создавать объекты;
- `update_permission` - изменять свои объекты;
- `update_all_permission` - изменять все объекты;
- `delete_permission` - удалять свои объекты;
- `delete_all_permission` - удалять все объекты.

Если пользователь не определен по токену, API возвращает `401`.

Если пользователь определен, но нужного права нет, API возвращает `403`.
