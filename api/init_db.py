"""Database initialization script."""
import os
import json
import logging
from typing import Dict, Any, List
from pathlib import Path
from sqlalchemy.orm import Session

from .models import FAQ, Procedure
from .database import get_db

logger = logging.getLogger(__name__)

def load_faqs(db: Session, faqs_path: str) -> None:
    """Load FAQs from JSON file into database."""
    try:
        if not os.path.exists(faqs_path):
            logger.warning(f"FAQs file not found at {faqs_path}")
            return
            
        with open(faqs_path, 'r', encoding='utf-8') as f:
            faqs_data = json.load(f)
            
        for faq in faqs_data:
            for message in faq.get('messages', []):
                db_faq = FAQ(
                    topic=faq.get('topic', 'General'),
                    question=message.get('question', ''),
                    answer=message.get('answer', ''),
                    is_active=True
                )
                db.add(db_faq)
                
        db.commit()
        logger.info(f"Loaded {len(faqs_data)} FAQs into database")
        
    except Exception as e:
        logger.error(f"Error loading FAQs: {e}")
        db.rollback()

def load_procedures(db: Session, procedures_path: str) -> None:
    """Load procedures from markdown files into database."""
    try:
        if not os.path.exists(procedures_path):
            logger.warning(f"Procedures directory not found at {procedures_path}")
            return
            
        for file_name in os.listdir(procedures_path):
            if file_name.endswith('.md'):
                file_path = os.path.join(procedures_path, file_name)
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                title = file_name.replace('.md', '').replace('_', ' ').title()
                db_procedure = Procedure(
                    title=title,
                    filename=file_name,
                    content=content,
                    is_active=True
                )
                db.add(db_procedure)
                
        db.commit()
        logger.info(f"Loaded procedures from {procedures_path} into database")
        
    except Exception as e:
        logger.error(f"Error loading procedures: {e}")
        db.rollback()

def initialize_database() -> None:
    """Initialize the database with FAQs and procedures."""
    logger.info("Starting database initialization")
    
    try:
        # Get database session
        db = next(get_db())
        
        # Clear existing data
        db.query(FAQ).delete()
        db.query(Procedure).delete()
        db.commit()
        
        # Configure paths
        base_path = Path(__file__).parent.parent
        docs_path = base_path / "docs" / "procedures"
        faqs_path = base_path / "data" / "faqs.json"
        
        # Load content
        load_faqs(db, str(faqs_path))
        load_procedures(db, str(docs_path))
        
        logger.info("Database initialization complete")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise