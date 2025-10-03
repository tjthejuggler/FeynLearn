"""
Manager for housekeeping operations including prompt generation.
"""

from typing import Dict, List, Set
from feynlearn.storage import SessionRepository
from .storage import HousekeepingStorage


class HousekeepingManager:
    """Manages housekeeping operations for Dewey decimal labels."""
    
    def __init__(self, session_repo: SessionRepository, storage: HousekeepingStorage):
        """
        Initialize housekeeping manager.
        
        Args:
            session_repo: Repository for accessing session data
            storage: Storage for housekeeping labels
        """
        self.session_repo = session_repo
        self.storage = storage
    
    def get_unlabeled_dewey_codes(self) -> List[str]:
        """
        Get all Dewey codes from sessions that don't have labels yet.
        Includes all hierarchy levels (e.g., for 791.34: 700, 790, 791, 791.3, 791.34).
        
        Returns:
            List of Dewey codes without labels
        """
        # Get all sessions
        sessions = self.session_repo.get_all(limit=10000)
        
        # Collect all unique Dewey codes including hierarchy
        dewey_codes: Set[str] = set()
        for session in sessions:
            if session.dewey_decimal and session.dewey_decimal.strip():
                code = session.dewey_decimal
                dewey_codes.add(code)
                
                # Add all hierarchy levels
                # For 791.34, add: 700, 790, 791, 791.3
                if len(code) >= 3:
                    # Main category (e.g., 700)
                    main = code[0] + "00"
                    dewey_codes.add(main)
                    
                    # Division (e.g., 790)
                    if len(code) >= 3:
                        division = code[:2] + "0"
                        dewey_codes.add(division)
                    
                    # Section (e.g., 791)
                    if len(code) >= 3:
                        section = code[:3]
                        dewey_codes.add(section)
                    
                    # Subsection (e.g., 791.3)
                    if "." in code:
                        parts = code.split(".")
                        if len(parts) == 2 and len(parts[1]) > 1:
                            # Add intermediate levels like 791.3 for 791.34
                            for i in range(1, len(parts[1])):
                                subsection = f"{parts[0]}.{parts[1][:i]}"
                                dewey_codes.add(subsection)
        
        # Get existing labels
        existing_labels = self.storage.get_all_labels()
        
        # Filter out codes that already have labels
        unlabeled = [code for code in sorted(dewey_codes) if code not in existing_labels]
        
        return unlabeled
    
    def generate_prompt_for_labels(self) -> str:
        """
        Generate a prompt for an LLM to provide labels for unlabeled Dewey codes.
        
        Returns:
            Formatted prompt string
        """
        unlabeled_codes = self.get_unlabeled_dewey_codes()
        
        if not unlabeled_codes:
            return "All Dewey decimal codes in your database already have labels."
        
        prompt = """You are a librarian expert in the Dewey Decimal Classification system. 

I have the following Dewey decimal codes in my knowledge database that need descriptive labels. For each code, provide a clear, concise label that describes what that specific code represents.

Please respond with ONLY a valid JSON object in this exact format (no markdown, no code blocks, just the JSON):

{
  "dewey_code_1": "Description of what this code represents",
  "dewey_code_2": "Description of what this code represents",
  ...
}

Here are the Dewey decimal codes that need labels:

"""
        
        for code in unlabeled_codes:
            prompt += f"- {code}\n"
        
        prompt += """

Remember: Respond with ONLY the JSON object, nothing else. The JSON should be valid and parseable."""
        
        return prompt
    
    def import_labels_from_json(self, labels_dict: Dict[str, str], merge: bool = True) -> Dict[str, any]:
        """
        Import labels from a JSON dictionary.
        
        Args:
            labels_dict: Dictionary mapping Dewey codes to labels
            merge: If True, merge with existing labels. If False, replace all labels.
            
        Returns:
            Dictionary with import statistics
        """
        if merge:
            count = self.storage.update_labels(labels_dict)
        else:
            count = self.storage.import_labels(labels_dict)
        
        return {
            "imported_count": count,
            "merge": merge,
            "total_labels": len(self.storage.get_all_labels())
        }
    
    def get_label_for_code(self, dewey_code: str) -> str:
        """
        Get the label for a Dewey code, with fallback to code itself.
        
        Args:
            dewey_code: The Dewey decimal code
            
        Returns:
            The label if found, otherwise the code itself
        """
        label = self.storage.get_label(dewey_code)
        return label if label else dewey_code
    
    def get_all_labels(self) -> Dict[str, str]:
        """
        Get all stored labels.
        
        Returns:
            Dictionary mapping Dewey codes to labels
        """
        return self.storage.get_all_labels()
    
    def get_statistics(self) -> Dict[str, any]:
        """
        Get statistics about labels.
        
        Returns:
            Dictionary with label statistics
        """
        sessions = self.session_repo.get_all(limit=10000)
        all_codes = set()
        for session in sessions:
            if session.dewey_decimal and session.dewey_decimal.strip():
                all_codes.add(session.dewey_decimal)
        
        labeled_codes = set(self.storage.get_all_labels().keys())
        unlabeled_codes = all_codes - labeled_codes
        
        return {
            "total_dewey_codes": len(all_codes),
            "labeled_codes": len(labeled_codes),
            "unlabeled_codes": len(unlabeled_codes),
            "coverage_percentage": round((len(labeled_codes) / len(all_codes) * 100) if all_codes else 0, 2)
        }