from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import API_TITLE, API_VERSION
from app.database import get_session
from app.errors import integrity_error_handler
from app.routers import comments, labels, projects, tasks, users

app = FastAPI(title=API_TITLE, version=API_VERSION)
app.add_exception_handler(IntegrityError, integrity_error_handler)

app.include_router(users.router, prefix="/v1")
app.include_router(projects.router, prefix="/v1")
app.include_router(labels.router, prefix="/v1")
app.include_router(tasks.router, prefix="/v1")
app.include_router(comments.router, prefix="/v1")


@app.get("/health", tags=["service"])
def health(session: Session = Depends(get_session)) -> dict[str, str]:
    session.execute(text("select 1"))
    return {"status": "ok"}
