from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List
from datetime import datetime
from uuid import uuid4
import re

router = APIRouter()

class ImportRequest(BaseModel):
    json_data: Dict[str, Any]

def transform_llm_json(data: Dict[str, Any]) -> Dict[str, Any]:
    """Transform LLM output format to our internal format"""
    
    # Create transformed data
    transformed = {}
    
    # Handle session_id - generate valid UUID if needed
    session_id = data.get('session_id', '')
    try:
        # Try to use as-is if it's a valid UUID
        from uuid import UUID
        UUID(session_id)
        transformed['session_id'] = session_id
    except:
        # Generate new UUID
        transformed['session_id'] = str(uuid4())
    
    # Handle timestamp
    transformed['timestamp'] = data.get('timestamp', datetime.now().isoformat())
    
    # Handle dewey_decimal - extract from topic or use default
    dewey = data.get('dewey_decimal', data.get('dewey', '000'))
    transformed['dewey_decimal'] = dewey
    
    # Handle subject_title - use topic if subject_title missing
    topic = data.get('topic', data.get('subject_title', 'Untitled'))
    transformed['subject_title'] = topic
    
    # Handle subject_hierarchy - generate from topic if missing
    hierarchy = data.get('subject_hierarchy')
    if not hierarchy:
        # Try to infer from dewey or use topic
        # Extract main category (first digit * 100, e.g., "791.34" -> "700")
        if dewey and len(dewey) >= 3:
            dewey_main = dewey[0] + '00'
        else:
            dewey_main = dewey.split('.')[0] if '.' in dewey else dewey
        
        dewey_categories = {
            '000': 'Computer science & information',
            '100': 'Philosophy & psychology',
            '200': 'Religion',
            '300': 'Social sciences',
            '400': 'Language',
            '500': 'Science',
            '600': 'Technology',
            '700': 'Arts & recreation',
            '800': 'Literature',
            '900': 'History & geography'
        }
        main_category = dewey_categories.get(dewey_main, 'General Knowledge')
        hierarchy = [main_category, topic]
    transformed['subject_hierarchy'] = hierarchy
    
    # Transform claims
    claims = []
    for claim in data.get('claims', []):
        transformed_claim = {}
        
        # Handle claim_id - always generate valid UUID
        claim_id = claim.get('claim_id', claim.get('id', ''))
        # Always generate a new UUID (don't trust incoming IDs)
        transformed_claim['claim_id'] = str(uuid4())
        
        # Copy text
        transformed_claim['text'] = claim.get('text', claim.get('statement', ''))
        
        # Copy is_true
        transformed_claim['is_true'] = claim.get('is_true', claim.get('correct', True))
        
        # Handle confidence - convert number to string
        confidence = claim.get('confidence', 'medium')
        if isinstance(confidence, (int, float)):
            # Convert 0-1 scale to low/medium/high
            if confidence < 0.4:
                confidence = 'low'
            elif confidence < 0.7:
                confidence = 'medium'
            else:
                confidence = 'high'
        transformed_claim['confidence'] = confidence
        
        # Handle error_type
        transformed_claim['error_type'] = claim.get('error_type')
        
        # Handle correct_version
        transformed_claim['correct_version'] = claim.get('correct_version', claim.get('correction'))
        
        # Handle reasoning_gap - only set if is_true is False
        is_true = transformed_claim['is_true']
        if not is_true:
            transformed_claim['reasoning_gap'] = claim.get('reasoning_gap', claim.get('explanation'))
        # If is_true is True, don't set reasoning_gap at all (leave it out)
        
        claims.append(transformed_claim)
    
    transformed['claims'] = claims
    
    # Transform unknown_facts
    unknown_facts = []
    for fact in data.get('unknown_facts', []):
        transformed_fact = {}
        
        # Handle fact_id - always generate valid UUID
        fact_id = fact.get('fact_id', fact.get('id', ''))
        # Always generate a new UUID (don't trust incoming IDs)
        transformed_fact['fact_id'] = str(uuid4())
        
        # Handle description - use question if description missing
        description = fact.get('description', fact.get('question', fact.get('topic', '')))
        transformed_fact['description'] = description
        
        # Handle category
        transformed_fact['category'] = fact.get('category', 'gap')
        
        # Handle related_claims
        related = fact.get('related_claims', fact.get('related_to', []))
        if isinstance(related, str):
            related = [related]
        transformed_fact['related_claims'] = related
        
        unknown_facts.append(transformed_fact)
    
    transformed['unknown_facts'] = unknown_facts
    
    # Handle metadata
    metadata = data.get('metadata', {})
    if not isinstance(metadata, dict):
        metadata = {}
    
    # Ensure required metadata fields
    if 'session_type' not in metadata:
        metadata['session_type'] = 'explanation'
    
    transformed['metadata'] = metadata
    
    return transformed

@router.post("/import/session")
def import_session_json(request: ImportRequest):
    """Import a session from JSON data (handles LLM output format)"""
    try:
        from feynlearn.models.schemas import LearningSession
        from feynlearn.storage import get_session, SessionRepository
        from feynlearn.housekeeping.storage import HousekeepingStorage
        
        # Transform LLM format to our format
        transformed_data = transform_llm_json(request.json_data)
        
        # Import dewey_labels if present in the original data
        if 'dewey_labels' in request.json_data and isinstance(request.json_data['dewey_labels'], dict):
            try:
                housekeeping_storage = HousekeepingStorage()
                count = housekeeping_storage.update_labels(request.json_data['dewey_labels'])
                print(f"Imported {count} Dewey decimal labels into housekeeping storage")
            except Exception as e:
                print(f"Warning: Failed to import Dewey labels: {e}")
        
        # Validate with Pydantic
        session = LearningSession(**transformed_data)
        
        # Save to database
        with get_session() as db_session:
            repo = SessionRepository(db_session)
            
            # Check for duplicate content (not just session_id)
            existing_sessions = repo.get_all()
            for existing in existing_sessions:
                if (existing.subject_title == session.subject_title and
                    existing.dewey_decimal == session.dewey_decimal):
                    # Compare claim texts
                    existing_claim_texts = {c.text for c in existing.claims}
                    new_claim_texts = {c.text for c in session.claims}
                    
                    if existing_claim_texts == new_claim_texts:
                        raise HTTPException(
                            status_code=400,
                            detail="This session has already been imported"
                        )
            
            # Check for session_id collision (shouldn't happen with UUIDs, but just in case)
            if repo.exists(str(session.session_id)):
                raise HTTPException(
                    status_code=400,
                    detail=f"Session {session.session_id} already exists. Please try again or use a different session."
                )
            
            repo.create(session)
        
        return {
            "success": True,
            "session_id": str(session.session_id),
            "message": "Session imported successfully",
            "claims_count": len(session.claims),
            "unknown_facts_count": len(session.unknown_facts)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        # Provide helpful error message
        error_msg = str(e)
        if "validation error" in error_msg.lower():
            raise HTTPException(
                status_code=400,
                detail=f"Invalid session data: {error_msg}"
            )
        else:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to import session: {error_msg}"
            )