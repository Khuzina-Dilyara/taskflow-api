from typing import TypeVar

from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.models import Base

ModelT = TypeVar("ModelT", bound=Base)


def get_or_404(session: Session, model: type[ModelT], obj_id: int) -> ModelT:
    obj = session.get(model, obj_id)
    if obj is None:
        raise HTTPException(404, f"{model.__name__.lower()} {obj_id} not found")
    return obj


def apply_changes(obj: Base, payload: BaseModel) -> None:
    for field, value in payload.model_dump(exclude_unset=True).items():
        if value is None and not obj.__table__.columns[field].nullable:
            raise HTTPException(422, f"{field} cannot be null")
        setattr(obj, field, value)
