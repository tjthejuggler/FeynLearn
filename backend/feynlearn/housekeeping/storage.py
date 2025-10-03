"""
Storage for housekeeping labels and metadata.
"""

import json
from pathlib import Path
from typing import Dict, Optional


class HousekeepingStorage:
    """Manages storage and retrieval of Dewey decimal labels."""
    
    def __init__(self, storage_path: Optional[Path] = None):
        """
        Initialize housekeeping storage.
        
        Args:
            storage_path: Path to store housekeeping data. Defaults to data/housekeeping_labels.json
        """
        if storage_path is None:
            # Default to data directory in backend
            storage_path = Path(__file__).parent.parent.parent / "data" / "housekeeping_labels.json"
        
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize with empty dict if file doesn't exist
        if not self.storage_path.exists():
            self._save_labels({})
    
    def get_label(self, dewey_code: str) -> Optional[str]:
        """
        Get the label for a specific Dewey code.
        
        Args:
            dewey_code: The Dewey decimal code (e.g., "791.34")
            
        Returns:
            The label string if found, None otherwise
        """
        labels = self._load_labels()
        return labels.get(dewey_code)
    
    def get_all_labels(self) -> Dict[str, str]:
        """
        Get all stored labels.
        
        Returns:
            Dictionary mapping Dewey codes to labels
        """
        return self._load_labels()
    
    def set_label(self, dewey_code: str, label: str) -> None:
        """
        Set the label for a specific Dewey code.
        
        Args:
            dewey_code: The Dewey decimal code
            label: The label text
        """
        labels = self._load_labels()
        labels[dewey_code] = label
        self._save_labels(labels)
    
    def import_labels(self, labels_dict: Dict[str, str]) -> int:
        """
        Import multiple labels at once, replacing existing ones.
        
        Args:
            labels_dict: Dictionary mapping Dewey codes to labels
            
        Returns:
            Number of labels imported
        """
        self._save_labels(labels_dict)
        return len(labels_dict)
    
    def update_labels(self, labels_dict: Dict[str, str]) -> int:
        """
        Update labels, merging with existing ones.
        
        Args:
            labels_dict: Dictionary mapping Dewey codes to labels
            
        Returns:
            Number of labels updated
        """
        existing = self._load_labels()
        existing.update(labels_dict)
        self._save_labels(existing)
        return len(labels_dict)
    
    def clear_labels(self) -> None:
        """Clear all stored labels."""
        self._save_labels({})
    
    def _load_labels(self) -> Dict[str, str]:
        """Load labels from storage file."""
        try:
            with open(self.storage_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def _save_labels(self, labels: Dict[str, str]) -> None:
        """Save labels to storage file."""
        with open(self.storage_path, 'w', encoding='utf-8') as f:
            json.dump(labels, f, indent=2, ensure_ascii=False)