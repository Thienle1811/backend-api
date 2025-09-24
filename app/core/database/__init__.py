"""
Database Package - Database connection and model registry
"""

from .connection import engine, init_db

# Re-export commonly used items
__all__ = ["engine", "init_db"]
