from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..schemas.document import DocumentResponse
from ..services.auth_service import get_current_user
from ..services.document_service import get_documents, upload_document, delete_document

router = APIRouter()


@router.get("/knowledge-bases/{kb_id}/documents", response_model=list[DocumentResponse])
def list_documents(
    kb_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_documents(db, kb_id, current_user.id)


@router.post("/knowledge-bases/{kb_id}/documents/upload", response_model=DocumentResponse)
def upload_document_route(
    kb_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return upload_document(db, kb_id, current_user.id, file)


@router.delete("/documents/{doc_id}")
def delete_document_route(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return delete_document(db, doc_id, current_user.id)