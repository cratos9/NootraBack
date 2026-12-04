from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.session import get_db
from api.dependencies.auth import get_current_user
from schemas.fast_note import FastNoteCreate, FastNoteResponse
from services import fast_note as fast_note_service


router = APIRouter(
    prefix="/fast-notes",
    tags=["Fast Notes"]
)


# Create a fast note
@router.post(
    "/",
    response_model=FastNoteResponse,
    status_code=status.HTTP_201_CREATED
)
def create_fast_note(
    data: FastNoteCreate,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    return fast_note_service.create_fast_note(
        db=db,
        data=data,
        user_id=current_user
    )


# Get all fast notes belonging to the authenticated user
@router.get(
    "/",
    response_model=list[FastNoteResponse]
)
def get_fast_notes(
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    return fast_note_service.get_fast_notes(
        db=db,
        user_id=current_user
    )


# Delete a fast note
@router.delete(
    "/{note_id}",
    response_model=dict[str, str],
    status_code=status.HTTP_200_OK
)
def delete_fast_note(
    note_id: UUID,
    db: Session = Depends(get_db),
    current_user: UUID = Depends(get_current_user)
):
    deleted = fast_note_service.delete_fast_note(
        db=db,
        note_id=note_id,
        user_id=current_user
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Fast note not found"
        )

    return {
        "message": "Fast note deleted successfully"
    }
