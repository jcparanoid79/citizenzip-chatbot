from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
import uuid
import logging

from ..database import get_db
from ..services import ChatService
from ..config import settings
from pydantic import BaseModel

logger = logging.getLogger(__name__)

router = APIRouter(prefix=f"{settings.api_prefix}/chat", tags=["chat"])

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    response: str
    source: Optional[str]
    needs_human_handoff: bool
    session_id: str

@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """Send a message to the chatbot"""
    try:
        # Import at function level to avoid circular imports
        from api.main import qa_chain
        from src.main import handle_query
        
        # Check if chatbot is initialized
        if qa_chain is None:
            logger.error("Chat request received but qa_chain is not initialized")
            raise HTTPException(
                status_code=503, 
                detail="Chatbot is not initialized. Please try again in a few moments."
            )
        
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())
        
        # Prepare the query with context if available
        query = request.message
        if request.context:
            context_str = " ".join([f"{k}: {v}" for k, v in request.context.items()])
            query = f"Context: {context_str}\nQuestion: {request.message}"
        
        # Handle the query using the existing chatbot logic
        result = handle_query(query, qa_chain)
        
        # Store the conversation in the database
        try:
            ChatService.add_message_to_session(
                db, session_id, "user", request.message
            )
        except Exception as e:
            logger.error(f"Failed to store user message: {e}")
        
        # Get source document if available
        source_docs = result.get("source_documents", [])
        source_doc = source_docs[0].metadata.get("source") if source_docs else None
        needs_handoff = len(result.get("result", "").strip()) < 20
        
        try:
            ChatService.add_message_to_session(
                db, session_id, "assistant", result.get("result", ""), 
                source_document=source_doc, 
                needs_human_handoff=needs_handoff
            )
        except Exception as e:
            logger.error(f"Failed to store assistant message: {e}")
        
        return ChatResponse(
            response=result.get("result", ""),
            source=source_doc,
            needs_human_handoff=needs_handoff,
            session_id=session_id
        )
        
    except HTTPException:
        raise  # Re-raise HTTP exceptions
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        return ChatResponse(
            response="Lo siento, hubo un error procesando tu mensaje. Por favor intenta de nuevo en unos momentos.",
            source=None,
            needs_human_handoff=True,
            session_id=request.session_id or str(uuid.uuid4())
        )

class MessageResponse(BaseModel):
    role: str
    content: str
    timestamp: str
    source_document: Optional[str]
    needs_human_handoff: bool = False

class ConversationHistoryResponse(BaseModel):
    session_id: str
    messages: List[MessageResponse]

@router.get("/{session_id}", response_model=ConversationHistoryResponse)
async def get_conversation_history(session_id: str, db: Session = Depends(get_db)):
    """Get conversation history for a session"""
    try:
        messages = ChatService.get_session_messages(db, session_id)
        if not messages:
            logger.warning(f"No messages found for session {session_id}")
            return ConversationHistoryResponse(session_id=session_id, messages=[])

        return ConversationHistoryResponse(
            session_id=session_id,
            messages=[
                MessageResponse(
                    role=getattr(msg, 'role', ''),
                    content=getattr(msg, 'content', ''),
                    timestamp=getattr(msg, 'timestamp').isoformat(),
                    source_document=getattr(msg, 'source_document', None),
                    needs_human_handoff=bool(getattr(msg, 'needs_human_handoff', False))
                )
                for msg in messages
            ]
        )
    except Exception as e:
        logger.error(f"Error retrieving conversation history for session {session_id}: {e}")
        return ConversationHistoryResponse(session_id=session_id, messages=[])

@router.delete("/{session_id}")
async def clear_conversation_history(session_id: str, db: Session = Depends(get_db)):
    """Clear conversation history for a session"""
    try:
        success = ChatService.clear_session(db, session_id)
        if not success:
            logger.warning(f"Attempted to clear nonexistent session {session_id}")
            raise HTTPException(status_code=404, detail="Session not found")
        logger.info(f"Successfully cleared conversation history for session {session_id}")
        return {"message": "Conversation history cleared"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error clearing conversation history for session {session_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error clearing conversation history"
        )