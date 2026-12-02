"""Authenticated file upload endpoints."""

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, verify_resource_owner
from app.database.database import get_db
from app.models.user import User
from app.schemas.upload_schema import UploadResponse
from app.services.upload_service import UploadService


# Mount upload routes under /api/upload
router = APIRouter(
    prefix="/api/upload",
    tags=["Upload"],
)


# Upload a document for the authenticated user
@router.post(
    "/",
    response_model=UploadResponse,
    summary="Upload File",
    description="Upload a file for the authenticated account.",
)
def upload_file(
    user_id: int = Query(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Enforce per-user ownership on uploads
    verify_resource_owner(
        user_id,
        current_user,
        "You can only upload files for your own account.",
    )

    return UploadService.upload_file(
        db=db,
        user_id=current_user.id,
        file=file,
    )


# List uploaded files belonging to the authenticated user
@router.get(
    "/{user_id}",
    response_model=list[UploadResponse],
    summary="List User Files",
)
def list_files(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Enforce per-user ownership on file listings
    verify_resource_owner(
        user_id,
        current_user,
        "You can only access your own files.",
    )

    return UploadService.list_files(
        db=db,
        user_id=current_user.id,
    )


# Delete an uploaded file only if owned by the authenticated user
@router.delete(
    "/{file_id}",
    summary="Delete File",
)
def delete_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Enforce per-user ownership during deletion
    deleted = UploadService.delete_file(
        db=db,
        file_id=file_id,
        user_id=current_user.id,
    )

    if deleted is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found.",
        )

    return {"message": "File deleted successfully."}
