# Habit Tracker API

Бэкенд SPA-приложения для полезных и приятных привычек по концепции
«Атомных привычек».

## Реализовано

- регистрация и JWT-авторизация;
- CRUD только собственных привычек;
- отдельный список публичных привычек без редактирования;
- LimitOffsetPagination по 5 элементов;
- все валидаторы из задания;
- Telegram-напоминания через Celery;
- периодический запуск через Celery Beat каждую минуту;
- CORS для локальных frontend-доменов;
- Swagger UI, ReDoc и OpenAPI Schema;
- автоматические тесты, coverage 80%+, Ruff.

## Быстрый запуск на Windows

```powershell
cd C:\Users\MSI\PycharmProjects\habit_tracker_project
poetry install
.\setup_env.ps1
poetry run python manage.py migrate
poetry run python manage.py createsuperuser
poetry run python manage.py runserver
```

Документация:

- `http://127.0.0.1:8000/api/docs/`
- `http://127.0.0.1:8000/api/redoc/`
- `http://127.0.0.1:8000/api/schema/`

## Celery

Worker, отдельный терминал:

```powershell
poetry run celery -A config.celery:app worker --loglevel=info --pool=solo
```

Beat, отдельный терминал:

```powershell
poetry run celery -A config.celery:app beat --loglevel=info
```

## Telegram

1. Создайте бота через BotFather.
2. Укажите токен в `.env` как `TELEGRAM_BOT_TOKEN`.
3. Отправьте своему боту `/start`.
4. Получите chat ID:

```powershell
poetry run python manage.py show_telegram_updates
```

5. Сохраните chat ID через `PATCH /api/users/me/`:

```json
{
  "telegram_chat_id": "123456789"
}
```

## Основные эндпоинты

- `POST /api/users/register/`
- `POST /api/users/token/`
- `POST /api/users/token/refresh/`
- `GET, PATCH, PUT /api/users/me/`
- `GET, POST /api/habits/`
- `GET, PUT, PATCH, DELETE /api/habits/{id}/`
- `GET /api/habits/public/`

Пагинация:

```text
GET /api/habits/?limit=5&offset=0
```

## Финальная проверка

```powershell
.\check_project.ps1
```

## Переменные окружения

Скопируйте структуру из `.env.template`. Файл `.env` не добавляется в Git.
