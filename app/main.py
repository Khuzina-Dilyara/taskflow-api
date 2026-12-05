from contextlib import asynccontextmanager
import logging

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from app.logs import configure
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import API_TITLE, API_VERSION
from app.database import get_session
from app.errors import integrity_error_handler
from app.routers import comments, labels, projects, tasks, users

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app):
    configure()
    logger.info("Starting TaskFlow API")
    yield


app = FastAPI(lifespan=lifespan, title=API_TITLE, version=API_VERSION)
app.add_exception_handler(IntegrityError, integrity_error_handler)

app.include_router(users.router, prefix="/v1")
app.include_router(projects.router, prefix="/v1")
app.include_router(labels.router, prefix="/v1")
app.include_router(tasks.router, prefix="/v1")
app.include_router(comments.router, prefix="/v1")


@app.get("/health", tags=["service"])
def health(session: Session = Depends(get_session)) -> dict[str, str]:
    logger.debug("Checking database connection")
    try:
        session.execute(text("select 1"))
    except SQLAlchemyError:
        logger.critical("Database unavailable", exc_info=True)
        raise HTTPException(503, "database unavailable") from None
    return {"status": "ok"}


@app.exception_handler(SQLAlchemyError)
async def database_error(request, exc):
    logger.error(
        "Database operation failed", exc_info=(type(exc), exc, exc.__traceback__)
    )
    return JSONResponse(
        status_code=500, content={"detail": "database operation failed"}
    )


@app.middleware("http")
async def report_result(request, call_next):
    response = await call_next(request)
    route = getattr(request.scope.get("route"), "path", "unknown")
    if 400 <= response.status_code < 500:
        logger.warning("Rejected request for %s (%d)", route, response.status_code)
    elif response.status_code < 400:
        logger.info("Completed request for %s (%d)", route, response.status_code)
    return response
