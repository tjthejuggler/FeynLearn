"""
Dewey Decimal Classification System implementation.

This module provides functionality for working with the Dewey Decimal Classification
system, including validation, hierarchy navigation, and category search.
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Optional


class DeweyClassifier:
    """
    Handles Dewey Decimal Classification operations.
    
    Provides methods for validating Dewey codes, navigating the classification
    hierarchy, and searching categories.
    """
    
    def __init__(self):
        """Initialize the classifier by loading Dewey data."""
        self._data: Dict[str, Dict] = {}
        self._load_data()
    
    def _load_data(self) -> None:
        """Load Dewey Decimal data from JSON file."""
        data_path = Path(__file__).parent / "dewey_data.json"
        
        if not data_path.exists():
            raise FileNotFoundError(f"Dewey data file not found: {data_path}")
        
        with open(data_path, 'r', encoding='utf-8') as f:
            self._data = json.load(f)
    
    def validate_code(self, code: str) -> bool:
        """
        Validate a Dewey Decimal code.
        
        Checks if the code follows the correct format and exists in the system.
        Valid formats: "500", "510", "512.5", "512.54"
        
        Args:
            code: The Dewey code to validate
            
        Returns:
            True if the code is valid and exists, False otherwise
        """
        if not code:
            return False
        
        # Check format: digits, optionally followed by decimal and more digits
        if not re.match(r'^\d{3}(\.\d+)?$', code):
            return False
        
        # Extract the base code (before decimal point)
        base_code = code.split('.')[0]
        
        # Check if base code exists in our data
        return base_code in self._data
    
    def get_category(self, code: str) -> Optional[Dict]:
        """
        Get category information for a Dewey code.
        
        Args:
            code: The Dewey code to look up
            
        Returns:
            Dictionary with category info (title, level, parent) or None if not found
        """
        if not code:
            return None
        
        # Extract base code (before decimal point)
        base_code = code.split('.')[0]
        
        return self._data.get(base_code)
    
    def get_hierarchy(self, code: str) -> List[Dict]:
        """
        Get the full hierarchy from root to the specified code.
        
        Returns a list of categories from the top-level category down to
        the specified code, including all intermediate levels.
        
        Args:
            code: The Dewey code to get hierarchy for
            
        Returns:
            List of category dictionaries from root to code, empty list if code invalid
        """
        if not self.validate_code(code):
            return []
        
        hierarchy = []
        base_code = code.split('.')[0]
        current_code = base_code
        
        # Build hierarchy by following parent links
        while current_code:
            category = self._data.get(current_code)
            if not category:
                break
            
            # Add code to the category info
            category_with_code = {
                'code': current_code,
                **category
            }
            hierarchy.insert(0, category_with_code)
            
            # Move to parent
            current_code = category.get('parent')
        
        return hierarchy
    
    def get_children(self, code: str) -> List[Dict]:
        """
        Get immediate children of a Dewey category.
        
        Args:
            code: The parent Dewey code
            
        Returns:
            List of child category dictionaries with their codes
        """
        if not self.validate_code(code):
            return []
        
        base_code = code.split('.')[0]
        children = []
        
        for child_code, child_data in self._data.items():
            if child_data.get('parent') == base_code:
                children.append({
                    'code': child_code,
                    **child_data
                })
        
        # Sort by code
        children.sort(key=lambda x: x['code'])
        return children
    
    def get_parent(self, code: str) -> Optional[Dict]:
        """
        Get the parent category of a Dewey code.
        
        Args:
            code: The Dewey code to get parent for
            
        Returns:
            Parent category dictionary with code, or None if no parent or invalid code
        """
        category = self.get_category(code)
        if not category:
            return None
        
        parent_code = category.get('parent')
        if not parent_code:
            return None
        
        parent_category = self._data.get(parent_code)
        if not parent_category:
            return None
        
        return {
            'code': parent_code,
            **parent_category
        }
    
    def search_categories(self, query: str) -> List[Dict]:
        """
        Search for categories by title.
        
        Performs case-insensitive substring search on category titles.
        
        Args:
            query: The search query string
            
        Returns:
            List of matching category dictionaries with their codes
        """
        if not query:
            return []
        
        query_lower = query.lower()
        results = []
        
        for code, category in self._data.items():
            title = category.get('title', '')
            if query_lower in title.lower():
                results.append({
                    'code': code,
                    **category
                })
        
        # Sort by code
        results.sort(key=lambda x: x['code'])
        return results
    
    def get_all_categories(self) -> Dict[str, Dict]:
        """
        Get all Dewey categories.
        
        Returns:
            Dictionary mapping codes to category information
        """
        return self._data.copy()
    
    def get_top_level_categories(self) -> List[Dict]:
        """
        Get all top-level (level 1) categories.
        
        Returns:
            List of top-level category dictionaries with their codes
        """
        top_level = []
        
        for code, category in self._data.items():
            if category.get('level') == 1:
                top_level.append({
                    'code': code,
                    **category
                })
        
        # Sort by code
        top_level.sort(key=lambda x: x['code'])
        return top_level
    
    def format_code_with_title(self, code: str) -> str:
        """
        Format a Dewey code with its title.
        
        Args:
            code: The Dewey code
            
        Returns:
            Formatted string like "500 Science" or "Unknown" if invalid
        """
        category = self.get_category(code)
        if not category:
            return "Unknown"
        
        base_code = code.split('.')[0]
        return f"{base_code} {category['title']}"