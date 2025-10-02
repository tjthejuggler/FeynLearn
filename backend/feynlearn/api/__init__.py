"""
REST API module for FeynLearn.

This module provides the FastAPI application and route handlers
for the web visualization interface.
"""

from .main import app

__all__ = [
    "app",
]