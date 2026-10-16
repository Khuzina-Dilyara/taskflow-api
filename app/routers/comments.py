from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_session
from app.models import Comment
from app.routers.common import apply_changes, get_or_404
from app.schemas import CommentCreate, CommentRead, CommentUpdate

router = APIRouter(prefix="/comments", tags=["comments"])


@router.get("", response_model=list[CommentRead])
def list_comments(
    task_id: int | None = None, session: Session = Depends(get_session)
):
    query = select(Comment).order_by(Comment.id)
    if task_id is not None:
        query = query.where(Comment.task_id == task_id)
    return session.scalars(query).all()


@router.get("/{comment_id}", response_model=CommentRead)
def get_comment(comment_id: int, session: Session = Depends(get_session)):
    return get_or_404(session, Comment, comment_id)


@router.post("", response_model=CommentRead, status_code=201)
def create_comment(payload: CommentCreate, session: Session = Depends(get_session)):
    comment = Comment(**payload.model_dump())
    session.add(comment)
    session.commit()
    session.refresh(comment)
    return comment


@router.patch("/{comment_id}", response_model=CommentRead)
def update_comment(
    comment_id: int, payload: CommentUpdate, session: Session = Depends(get_session)
):
    comment = get_or_404(session, Comment, comment_id)
    apply_changes(comment, payload)
    session.commit()
    session.refresh(comment)
    return comment


@router.delete("/{comment_id}", status_code=204)
def delete_comment(comment_id: int, session: Session = Depends(get_session)) -> None:
    comment = get_or_404(session, Comment, comment_id)
    session.delete(comment)
    session.commit()
