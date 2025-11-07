from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
import uuid
import json

from .models import ChatSession, ChatMessage, FAQ, Procedure, Analytics

class ChatService:
    @staticmethod
    def create_session(db: Session, user_id: Optional[int] = None) -> ChatSession:
        """Create a new chat session"""
        session = ChatSession(
            session_id=str(uuid.uuid4()),
            user_id=user_id,
            is_active=True
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def get_session(db: Session, session_id: str) -> Optional[ChatSession]:
        """Get a chat session by ID"""
        return (
            db.query(ChatSession)
            .filter(
                ChatSession.session_id == session_id,
                ChatSession.is_active.is_(True)
            )
            .first()
        )

    @staticmethod
    def add_message_to_session(
        db: Session, 
        session_id: str, 
        role: str, 
        content: str, 
        source_document: Optional[str] = None,
        needs_human_handoff: bool = False
    ) -> ChatMessage:
        """Add a message to a chat session"""
        session = ChatService.get_session(db, session_id)
        if not session:
            # Create new session with provided session_id
            session = ChatSession(
                session_id=session_id,
                is_active=True
            )
            db.add(session)
            db.commit()
            db.refresh(session)
        
        message = ChatMessage(
            session_id=session.id,
            role=role,
            content=content,
            source_document=source_document,
            needs_human_handoff=needs_human_handoff
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message

    @staticmethod
    def get_session_messages(db: Session, session_id: str) -> List[ChatMessage]:
        """Get all messages for a session"""
        # Find the session by UUID
        session = db.query(ChatSession).filter(ChatSession.session_id == session_id).first()
        if not session:
            return []
            
        # Get all messages for this session
        messages = db.query(ChatMessage).filter(
            ChatMessage.session_id == session.id
        ).order_by(ChatMessage.timestamp).all()
        
        return messages

    @staticmethod
    def clear_session(db: Session, session_id: str) -> bool:
        """Clear a chat session"""
        session = ChatService.get_session(db, session_id)
        if not session:
            return False
        
        session.is_active = False  # type: ignore
        db.commit()
        return True

class ContentService:
    @staticmethod
    def get_all_faqs(db: Session) -> List[FAQ]:
        """Get all active FAQs"""
        return db.query(FAQ).filter(FAQ.is_active.is_(True)).all()  # type: ignore

    @staticmethod
    def create_faq(db: Session, topic: str, question: str, answer: str) -> FAQ:
        """Create a new FAQ entry"""
        faq = FAQ(
            topic=topic,
            question=question,
            answer=answer,
            is_active=True
        )
        db.add(faq)
        db.commit()
        db.refresh(faq)
        return faq

    @staticmethod
    def update_faq(db: Session, faq_id: int, topic: Optional[str] = None, 
                   question: Optional[str] = None, answer: Optional[str] = None) -> Optional[FAQ]:
        """Update an existing FAQ entry"""
        faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
        if not faq:
            return None
        
        if topic is not None:
            faq.topic = topic  # type: ignore
        if question is not None:
            faq.question = question  # type: ignore
        if answer is not None:
            faq.answer = answer  # type: ignore
        
        db.commit()
        db.refresh(faq)
        return faq

    @staticmethod
    def delete_faq(db: Session, faq_id: int) -> bool:
        """Delete a FAQ entry (soft delete)"""
        faq = db.query(FAQ).filter(FAQ.id == faq_id).first()
        if not faq:
            return False
        
        faq.is_active = False  # type: ignore
        db.commit()
        return True

    @staticmethod
    def get_all_procedures(db: Session) -> List[Procedure]:
        """Get all active procedures"""
        return db.query(Procedure).filter(Procedure.is_active.is_(True)).all()  # type: ignore

    @staticmethod
    def create_procedure(db: Session, title: str, filename: str, content: str) -> Procedure:
        """Create a new procedure document"""
        procedure = Procedure(
            title=title,
            filename=filename,
            content=content,
            is_active=True
        )
        db.add(procedure)
        db.commit()
        db.refresh(procedure)
        return procedure

class AnalyticsService:
    @staticmethod
    def log_metric(db: Session, metric_name: str, metric_value: Any, session_id: Optional[str] = None):
        """Log an analytics metric"""
        metric = Analytics(
            metric_name=metric_name,
            metric_value=json.dumps(metric_value) if isinstance(metric_value, (dict, list)) else str(metric_value),
            session_id=session_id
        )
        db.add(metric)
        db.commit()

    @staticmethod
    def get_usage_stats(db: Session) -> Dict[str, Any]:
        """Get usage statistics"""
        total_queries = db.query(ChatMessage).count()
        successful_responses = db.query(ChatMessage).filter(ChatMessage.needs_human_handoff.is_(False)).count()
        human_handoffs = db.query(ChatMessage).filter(ChatMessage.needs_human_handoff.is_(True)).count()
        
        # Get top questions (most common user messages)
        user_messages = db.query(ChatMessage).filter(ChatMessage.role == "user").all()
        question_counts = {}
        for msg in user_messages:
            question = msg.content.lower().strip()
            question_counts[question] = question_counts.get(question, 0) + 1
        
        top_questions = sorted(question_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            "total_queries": total_queries,
            "successful_responses": successful_responses,
            "human_handoffs": human_handoffs,
            "top_questions": [{"question": q, "count": c} for q, c in top_questions]
        }