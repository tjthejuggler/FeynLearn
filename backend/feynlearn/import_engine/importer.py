"""
Import Engine Importer

Handles importing learning sessions from JSON files into the database.
"""

import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict
from uuid import uuid4

from feynlearn.models.schemas import LearningSession
from feynlearn.storage import get_session, SessionRepository
from feynlearn.housekeeping.storage import HousekeepingStorage
from .exceptions import DuplicateSessionError, ValidationError
from .validator import validate_json_file, validate_session_data, validate_dewey_code

logger = logging.getLogger(__name__)


class SessionImporter:
    """
    Handles importing learning sessions from JSON files.
    
    Provides methods to import single sessions, batch import from directories,
    and validate sessions without importing.
    """
    
    def __init__(self):
        """Initialize the SessionImporter."""
        self.housekeeping_storage = HousekeepingStorage()
    
    def import_session(
        self,
        file_path: Path,
        skip_duplicates: bool = False
    ) -> str:
        """
        Import a single learning session from a JSON file.
        
        Args:
            file_path: Path to the JSON file
            skip_duplicates: If True, skip duplicate sessions instead of raising error
            
        Returns:
            str: The session_id of the imported session
            
        Raises:
            ValidationError: If validation fails
            DuplicateSessionError: If session already exists and skip_duplicates is False
        """
        logger.info(f"Importing session from {file_path}")
        
        # Load and validate JSON
        data = validate_json_file(file_path)
        
        # Generate missing IDs and timestamp
        data = self._prepare_session_data(data)
        
        # Validate against schema
        session = validate_session_data(data)
        
        # Validate Dewey code format
        if not validate_dewey_code(session.dewey_decimal):
            raise ValidationError(
                f"Invalid Dewey Decimal code format: {session.dewey_decimal}. "
                f"Expected format: XXX or XXX.X (e.g., '500' or '530.1')"
            )
        
        # Check for duplicates
        with get_session() as db_session:
            repo = SessionRepository(db_session)
            
            if repo.exists(str(session.session_id)):
                if skip_duplicates:
                    logger.info(f"Skipping duplicate session {session.session_id}")
                    return str(session.session_id)
                else:
                    raise DuplicateSessionError(
                        f"Session {session.session_id} already exists in database"
                    )
            
            # Import dewey_labels if present in the data
            if 'dewey_labels' in data and isinstance(data['dewey_labels'], dict):
                self._import_dewey_labels(data['dewey_labels'])
            
            # Import the session
            repo.create(session)
            db_session.commit()
        
        logger.info(f"Successfully imported session {session.session_id}")
        return str(session.session_id)
    
    def import_directory(
        self,
        directory: Path,
        skip_duplicates: bool = True
    ) -> List[str]:
        """
        Import all JSON files from a directory.
        
        Args:
            directory: Path to the directory containing JSON files
            skip_duplicates: If True, skip duplicate sessions
            
        Returns:
            List[str]: List of imported session IDs
            
        Raises:
            ValidationError: If directory doesn't exist or is not a directory
        """
        if not directory.exists():
            raise ValidationError(f"Directory not found: {directory}")
        
        if not directory.is_dir():
            raise ValidationError(f"Path is not a directory: {directory}")
        
        # Find all JSON files
        json_files = list(directory.glob("*.json"))
        
        if not json_files:
            logger.warning(f"No JSON files found in {directory}")
            return []
        
        logger.info(f"Found {len(json_files)} JSON files in {directory}")
        
        imported_ids = []
        errors = []
        
        for json_file in json_files:
            try:
                session_id = self.import_session(json_file, skip_duplicates)
                imported_ids.append(session_id)
                logger.info(f"✓ Imported {json_file.name}")
            except DuplicateSessionError as e:
                logger.warning(f"✗ Skipped {json_file.name}: {e}")
            except Exception as e:
                error_msg = f"✗ Failed to import {json_file.name}: {e}"
                logger.error(error_msg)
                errors.append(error_msg)
        
        logger.info(f"Import complete: {len(imported_ids)} sessions imported, "
                   f"{len(errors)} errors")
        
        if errors:
            logger.warning("Errors encountered during import:")
            for error in errors:
                logger.warning(f"  {error}")
        
        return imported_ids
    
    def validate_only(self, file_path: Path) -> bool:
        """
        Validate a JSON file without importing it.
        
        Args:
            file_path: Path to the JSON file
            
        Returns:
            bool: True if validation succeeds
            
        Raises:
            ValidationError: If validation fails
        """
        logger.info(f"Validating {file_path}")
        
        # Load and validate JSON
        data = validate_json_file(file_path)
        
        # Prepare data (generate IDs if needed)
        data = self._prepare_session_data(data)
        
        # Validate against schema
        session = validate_session_data(data)
        
        # Validate Dewey code format
        if not validate_dewey_code(session.dewey_decimal):
            raise ValidationError(
                f"Invalid Dewey Decimal code format: {session.dewey_decimal}. "
                f"Expected format: XXX or XXX.X (e.g., '500' or '530.1')"
            )
        
        logger.info(f"✓ Validation successful for {file_path}")
        logger.info(f"  Session ID: {session.session_id}")
        logger.info(f"  Subject: {session.subject_title}")
        logger.info(f"  Dewey: {session.dewey_decimal}")
        logger.info(f"  Claims: {len(session.claims)}")
        logger.info(f"  Unknown Facts: {len(session.unknown_facts)}")
        
        return True
    
    def _prepare_session_data(self, data: dict) -> dict:
        """
        Prepare session data by generating missing IDs and timestamp.
        
        Args:
            data: Raw session data dictionary
            
        Returns:
            dict: Prepared session data with all required fields
        """
        # Generate session_id if missing
        if 'session_id' not in data or not data['session_id']:
            data['session_id'] = str(uuid4())
            logger.debug(f"Generated session_id: {data['session_id']}")
        
        # Add timestamp if missing
        if 'timestamp' not in data or not data['timestamp']:
            data['timestamp'] = datetime.now().isoformat()
            logger.debug(f"Generated timestamp: {data['timestamp']}")
        
        # Generate claim_id for claims if missing
        if 'claims' in data:
            for claim in data['claims']:
                if 'claim_id' not in claim or not claim['claim_id']:
                    claim['claim_id'] = str(uuid4())
                    logger.debug(f"Generated claim_id: {claim['claim_id']}")
        
        # Generate fact_id for unknown_facts if missing
        if 'unknown_facts' in data:
            for fact in data['unknown_facts']:
                if 'fact_id' not in fact or not fact['fact_id']:
                    fact['fact_id'] = str(uuid4())
                    logger.debug(f"Generated fact_id: {fact['fact_id']}")
        
        return data
    
    def _import_dewey_labels(self, dewey_labels: Dict[str, str]) -> None:
        """
        Import Dewey decimal labels into housekeeping storage.
        
        Args:
            dewey_labels: Dictionary mapping Dewey codes to their labels
        """
        if not dewey_labels:
            return
        
        try:
            count = self.housekeeping_storage.update_labels(dewey_labels)
            logger.info(f"Imported {count} Dewey decimal labels into housekeeping storage")
        except Exception as e:
            logger.warning(f"Failed to import Dewey labels: {e}")