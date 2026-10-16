from fastapi import Request
from fastapi.responses import JSONResponse
from psycopg.errors import ForeignKeyViolation, UniqueViolation
from sqlalchemy.exc import IntegrityError


def integrity_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Нарушение ограничений БД — это конфликт запроса, а не ошибка сервера."""
    origin = getattr(exc, "orig", None)
    if isinstance(origin, UniqueViolation):
        detail = "value already exists"
    elif isinstance(origin, ForeignKeyViolation):
        detail = "related row is missing or still in use"
    else:
        detail = "request violates a database constraint"

    constraint = getattr(getattr(origin, "diag", None), "constraint_name", None)
    if constraint:
        detail = f"{detail}: {constraint}"
    return JSONResponse(status_code=409, content={"detail": detail})
