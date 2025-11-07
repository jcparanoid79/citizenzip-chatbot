from typing import List, Optional
import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from ..database import get_db
from ..services import ContentService
from ..config import settings
from ..auth import is_admin_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix=f"{settings.api_prefix}/content", tags=["content"])

class FAQResponse(BaseModel):
    id: int
    topic: str
    question: str
    answer: str
    created_at: str
    updated_at: str

class ProcedureResponse(BaseModel):
    id: int
    title: str
    filename: str
    content: str
    created_at: str
    updated_at: str

@router.get("/faqs", response_model=List[FAQResponse])
async def get_faqs(db: Session = Depends(get_db)):
    """Get all FAQs"""
    try:
        faqs = ContentService.get_all_faqs(db)
        return [
            FAQResponse(
                id=getattr(faq, 'id', 0),
                topic=getattr(faq, 'topic', ''),
                question=getattr(faq, 'question', ''),
                answer=getattr(faq, 'answer', ''),
                created_at=getattr(faq, 'created_at').isoformat(),
                updated_at=getattr(faq, 'updated_at').isoformat()
            )
            for faq in faqs
        ]
    except Exception as e:
        logger.error(f"Error retrieving FAQs: {e}")
        return []

@router.post("/faqs", response_model=FAQResponse)
async def create_faq(topic: str, question: str, answer: str, 
                    db: Session = Depends(get_db), 
                    current_user: str = Depends(is_admin_user)):
    """Create a new FAQ (admin only)"""
    faq = ContentService.create_faq(db, topic, question, answer)
    return FAQResponse(
        id=getattr(faq, 'id'),
        topic=getattr(faq, 'topic'),
        question=getattr(faq, 'question'),
        answer=getattr(faq, 'answer'),
        created_at=getattr(faq, 'created_at').isoformat(),
        updated_at=getattr(faq, 'updated_at').isoformat()
    )

@router.put("/faqs/{faq_id}", response_model=FAQResponse)
async def update_faq(faq_id: int, 
                    topic: Optional[str] = None, 
                    question: Optional[str] = None, 
                    answer: Optional[str] = None,
                    db: Session = Depends(get_db),
                    current_user: str = Depends(is_admin_user)):
    """Update an existing FAQ (admin only)"""
    faq = ContentService.update_faq(db, faq_id, topic, question, answer)
    if not faq:
        raise HTTPException(status_code=404, detail="FAQ not found")
    return FAQResponse(
        id=faq.id.scalar(),
        topic=faq.topic.scalar(),
        question=faq.question.scalar(),
        answer=faq.answer.scalar(),
        created_at=faq.created_at.isoformat(),
        updated_at=faq.updated_at.isoformat()
    )

@router.delete("/faqs/{faq_id}")
async def delete_faq(faq_id: int, db: Session = Depends(get_db),
                    current_user: str = Depends(is_admin_user)):
    """Delete a FAQ (admin only)"""
    success = ContentService.delete_faq(db, faq_id)
    if not success:
        raise HTTPException(status_code=404, detail="FAQ not found")
    return {"message": "FAQ deleted successfully"}

@router.get("/procedures", response_model=List[ProcedureResponse])
async def get_procedures(db: Session = Depends(get_db)):
    """Get all procedures"""
    try:
        procedures = ContentService.get_all_procedures(db)
        return [
            ProcedureResponse(
                id=getattr(proc, 'id', 0),
                title=getattr(proc, 'title', ''),
                filename=getattr(proc, 'filename', ''),
                content=getattr(proc, 'content', ''),
                created_at=getattr(proc, 'created_at').isoformat(),
                updated_at=getattr(proc, 'updated_at').isoformat()
            )
            for proc in procedures
        ]
    except Exception as e:
        logger.error(f"Error retrieving procedures: {e}")
        return []

@router.post("/procedures", response_model=ProcedureResponse)
async def create_procedure(title: str, filename: str, content: str,
                         db: Session = Depends(get_db),
                         current_user: str = Depends(is_admin_user)):
    """Create a new procedure (admin only)"""
    procedure = ContentService.create_procedure(db, title, filename, content)
    return ProcedureResponse(
        id=getattr(procedure, 'id'),
        title=getattr(procedure, 'title'),
        filename=getattr(procedure, 'filename'),
        content=getattr(procedure, 'content'),
        created_at=getattr(procedure, 'created_at').isoformat(),
        updated_at=getattr(procedure, 'updated_at').isoformat()
    )