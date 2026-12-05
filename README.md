# TaskFlow API

REST API для задач команды: пользователи, проекты, метки, задачи и комментарии.
FastAPI и SQLAlchemy 2 поверх PostgreSQL 16, схема базы создаётся миграциями Alembic,
всё поднимается одной командой через Docker Compose.

## Запуск

```bash
cp .env.example .env     # не обязательно: без файла возьмутся значения по умолчанию
docker compose up --build
```

Поднимается PostgreSQL, API дожидается его готовности, применяет миграции и слушает
`http://localhost:8000`. Интерактивная документация — `http://localhost:8000/docs`.

```bash
curl http://localhost:8000/health
{"status":"ok"}
```

Данные лежат в именованном томе `pgdata` и переживают `docker compose down`.
Чтобы стереть базу вместе с томом — `docker compose down -v`.

## Примеры запросов

Создать проект:

```bash
curl -X POST http://localhost:8000/v1/projects \
  -H 'Content-Type: application/json' \
  -d '{"name": "Онбординг", "description": "задачи на первую неделю"}'
```

```json
{
  "id": 1,
  "name": "Онбординг",
  "description": "задачи на первую неделю",
  "created_at": "2026-10-16T21:51:34.370025Z"
}
```

Создать задачу в этом проекте (исполнитель и метка не обязательны):

```bash
curl -X POST http://localhost:8000/v1/tasks \
  -H 'Content-Type: application/json' \
  -d '{"project_id": 1, "title": "Поднять окружение", "priority": "high"}'
```

```json
{
  "id": 1,
  "project_id": 1,
  "assignee_id": null,
  "label_id": null,
  "title": "Поднять окружение",
  "description": null,
  "status": "open",
  "priority": "high",
  "created_at": "2026-10-16T21:51:34.389412Z",
  "updated_at": "2026-10-16T21:51:34.389412Z"
}
```

Открытые задачи проекта и смена статуса:

```bash
curl 'http://localhost:8000/v1/tasks?project_id=1&status=open'
curl -X PATCH http://localhost:8000/v1/tasks/1 \
  -H 'Content-Type: application/json' \
  -d '{"status": "done"}'
```

## Ресурсы

Пять ресурсов: `users`, `projects`, `labels`, `tasks`, `comments`. У каждого одинаковый набор операций.

| Метод | URL | Ответ |
|---|---|---|
| `GET` | `/v1/{resource}` | `200`, список записей |
| `GET` | `/v1/{resource}/{id}` | `200` или `404` |
| `POST` | `/v1/{resource}` | `201` и созданная запись |
| `PATCH` | `/v1/{resource}/{id}` | `200` или `404` |
| `DELETE` | `/v1/{resource}/{id}` | `204` без тела |

Фильтры: `/v1/tasks?project_id=1&status=open` и `/v1/comments?task_id=1`.

Ошибки: `422` — некорректные данные (недопустимый статус, роль, цвет, лишнее поле в теле),
`409` — дубликат уникального поля или ссылка на несуществующую запись, `404` — записи нет.

## Поведение связей

- удаление проекта удаляет его задачи, а с ними и комментарии;
- удаление исполнителя или метки обнуляет соответствующее поле задачи;
- пользователя, у которого есть комментарии, удалить нельзя — вернётся `409`.

## Миграции

```bash
docker compose exec api alembic upgrade head
## downgrade base удаляет таблицы. Проверяйте откат исключительно на отдельной тестовой БД.
```

Alembic берёт адрес базы из `DATABASE_URL`. Схема меняется только миграциями:
`Base.metadata.create_all()` в приложении не вызывается.

## Переменные окружения

| Переменная | Назначение |
|---|---|
| `DATABASE_URL` | строка подключения SQLAlchemy; внутри compose указывает на хост `db` |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | учётные данные контейнера с базой |

Образец — в `.env.example`, реальный `.env` в репозиторий не попадает.

## Структура

```text
app/
  config.py      адрес базы и настройки приложения
  database.py    движок и сессия SQLAlchemy
  models.py      пять таблиц
  schemas.py     модели запросов и ответов
  errors.py      конфликты базы отдаются как 409
  routers/       по файлу на ресурс
alembic/         миграции
Dockerfile
docker-compose.yml
```

## Локальные проверки

Установите инструменты командой `python -m pip install -r requirements-dev.txt`. Выполните `ruff format --check .` и `ruff check .`. Направьте DATABASE_URL на отдельную пустую базу PostgreSQL 16, затем проверьте её схему и API:

```sh
alembic upgrade head
alembic downgrade base
alembic upgrade head
alembic upgrade head
alembic check
python -m pytest
```

## Демонстрация логов

```sh
docker compose exec -e LOG_LEVEL=DEBUG api python -m app.logs
docker compose logs api
```

Первая команда выводит пять учебных сообщений в отдельном процессе. Вторая показывает реальные события сервиса. В .env можно установить LOG_LEVEL в DEBUG, INFO, WARNING, ERROR или CRITICAL и применить изменение через `docker compose up -d`. Выводятся сообщения выбранного уровня и выше. Например, при WARNING видны отклонённые запросы и ошибки. Именованный Logger принимает сообщение, StreamHandler направляет его в stderr, Formatter задаёт вид строки. logger.error сообщает об ошибке. logger.exception вызывают внутри except, чтобы приложить стек текущего исключения. Форматтер приложения исключает сообщение драйвера, которое может содержать значения из БД.

Основа приложения и история исходной миграции сохранены из учебного образца. В подготовке и проверке доработок использован Codex. [Документация Python 3.12 по logging](https://docs.python.org/3.12/library/logging.html#logger-objects).
