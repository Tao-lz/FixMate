from datetime import date

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..schemas.document import (
    DocumentCategory,
    DocumentContextResponse,
    DocumentResponse,
)
from ..services.auth_service import get_current_user
from ..services.document_service import (
    delete_document,
    get_document_content,
    get_documents,
    upload_document,
)

router = APIRouter()


@router.get("/knowledge-bases/{kb_id}/documents", response_model=list[DocumentResponse])
def list_documents(
    kb_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_documents(db, kb_id, current_user.id)

@router.get("/documents/{doc_id}/content",response_model=DocumentContextResponse)
def get_document_content_route(
    doc_id:int,
    db:Session = Depends(get_db),
    current_user:User = Depends(get_current_user)
):
    return get_document_content(db,doc_id,current_user.id)



@router.post("/knowledge-bases/{kb_id}/documents/upload", response_model=DocumentResponse)
def upload_document_route(
    kb_id: int,
    file: UploadFile = File(...),
    doc_category: DocumentCategory = Form("other"),
    version_label: str = Form(""),
    effective_date: date | None = Form(None),
    is_active: bool = Form(True),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return upload_document(
        db=db,
        kb_id=kb_id,
        user_id=current_user.id,
        file=file,
        doc_category=doc_category,
        version_label=version_label,
        effective_date=effective_date,
        is_active=is_active,
    )


@router.delete("/documents/{doc_id}")
def delete_document_route(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return delete_document(db, doc_id, current_user.id)
