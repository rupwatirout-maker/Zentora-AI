"""Business logic for user-scoped uploaded files."""

import os
import shutil
import uuid

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.ai.rag.rag_service import RAGService
from app.core.config import settings
from app.models.uploaded_file import UploadedFile
from app.repositories.upload_repository import UploadRepository


class UploadService:
    """Handles uploaded files with per-user isolation."""

    # Save an uploaded file, record metadata, and index its contents
    @staticmethod
    def upload_file(
        db: Session,
        user_id: int,
        file: UploadFile,
    ) -> UploadedFile:
        # Ensure upload storage directory exists
        upload_dir = settings.UPLOAD_DIR
        os.makedirs(upload_dir, exist_ok=True)

        # Strip directory paths and generate a unique filename on disk
        safe_original_name = os.path.basename(file.filename or "upload.bin")
        file_extension = os.path.splitext(safe_original_name)[1]
        stored_filename = f"{uuid.uuid4().hex}{file_extension}"
        file_path = os.path.join(upload_dir, stored_filename)

        # Write uploaded bytes to local storage
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        file_size = os.path.getsize(file_path)

        # Persist file metadata scoped to the uploading user
        uploaded_file = UploadedFile(
            user_id=user_id,
            original_filename=safe_original_name,
            stored_filename=stored_filename,
            file_path=file_path,
            file_type=file.content_type or "application/octet-stream",
            file_size=file_size,
        )

        created_file = UploadRepository.create(db=db, uploaded_file=uploaded_file)

        # Index the document for retrieval scoped by user_id
        RAGService.index_document(
            file_path=created_file.file_path,
            file_id=str(created_file.id),
            user_id=user_id,
        )

        return created_file

    # Return only files uploaded by the requesting user
    @staticmethod
    def list_files(
        db: Session,
        user_id: int,
    ) -> list[UploadedFile]:
        return UploadRepository.get_all_by_user(db=db, user_id=user_id)

    # Delete an uploaded file only if owned by the requesting user
    @staticmethod
    def delete_file(
        db: Session,
        file_id: int,
        user_id: int,
    ) -> UploadedFile | None:
        uploaded_file = UploadRepository.get_by_id(db=db, file_id=file_id)

        # Enforce per-user ownership before removing files or vectors
        if uploaded_file is None or uploaded_file.user_id != user_id:
            return None

        # Remove physical file from disk if present
        if os.path.exists(uploaded_file.file_path):
            os.remove(uploaded_file.file_path)

        # Remove indexed vector chunks
        RAGService.delete_document(file_id=str(uploaded_file.id))

        # Remove database metadata row
        UploadRepository.delete(db=db, uploaded_file=uploaded_file)
        return uploaded_file
