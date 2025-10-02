"""
Database connection management for FeynLearn.

This module provides database connection utilities, session management,
and database initialization functions using SQLAlchemy 2.0.
"""

import logging
import os
from contextlib import contextmanager
from pathlib import Path
from typing import Generator, Optional

from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from feynlearn.models.database import Base

logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Manages database connections and sessions for FeynLearn.
    
    This class provides a centralized way to manage database connections,
    create sessions, and initialize the database schema.
    """
    
    def __init__(self, database_url: Optional[str] = None):
        """
        Initialize the DatabaseManager.
        
        Args:
            database_url: Database URL. If None, uses DATABASE_URL environment
                         variable or defaults to './data/feynlearn.db'
        """
        self.database_url = database_url or self._get_default_database_url()
        self._engine: Optional[Engine] = None
        self._session_factory: Optional[sessionmaker] = None
        
        logger.info(f"DatabaseManager initialized with URL: {self.database_url}")
    
    def _get_default_database_url(self) -> str:
        """
        Get the default database URL from environment or use default path.
        
        Returns:
            str: Database URL
        """
        # Check environment variable first
        env_url = os.getenv("DATABASE_URL")
        if env_url:
            return env_url
        
        # Use default SQLite database
        data_dir = Path("./data")
        data_dir.mkdir(exist_ok=True)
        db_path = data_dir / "feynlearn.db"
        
        return f"sqlite:///{db_path}"
    
    @property
    def engine(self) -> Engine:
        """
        Get or create the SQLAlchemy engine.
        
        Returns:
            Engine: SQLAlchemy engine instance
        """
        if self._engine is None:
            self._engine = self._create_engine()
        return self._engine
    
    def _create_engine(self) -> Engine:
        """
        Create a new SQLAlchemy engine with appropriate settings.
        
        Returns:
            Engine: Configured SQLAlchemy engine
        """
        # SQLite-specific settings
        if self.database_url.startswith("sqlite"):
            engine = create_engine(
                self.database_url,
                echo=False,  # Set to True for SQL query logging
                connect_args={"check_same_thread": False},  # Allow multi-threading
            )
            
            # Enable foreign key constraints for SQLite
            @event.listens_for(engine, "connect")
            def set_sqlite_pragma(dbapi_conn, connection_record):
                cursor = dbapi_conn.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.close()
            
            logger.info("Created SQLite engine with foreign key constraints enabled")
        else:
            # For other databases (PostgreSQL, MySQL, etc.)
            engine = create_engine(
                self.database_url,
                echo=False,
                pool_pre_ping=True,  # Verify connections before using
            )
            logger.info(f"Created database engine for: {self.database_url}")
        
        return engine
    
    @property
    def session_factory(self) -> sessionmaker:
        """
        Get or create the session factory.
        
        Returns:
            sessionmaker: SQLAlchemy session factory
        """
        if self._session_factory is None:
            self._session_factory = sessionmaker(
                bind=self.engine,
                autocommit=False,
                autoflush=False,
                expire_on_commit=False,
            )
        return self._session_factory
    
    @contextmanager
    def get_session(self) -> Generator[Session, None, None]:
        """
        Context manager for database sessions with automatic cleanup.
        
        Yields:
            Session: SQLAlchemy session
            
        Example:
            with db_manager.get_session() as session:
                session.add(obj)
                session.commit()
        """
        session = self.session_factory()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Session error, rolling back: {e}")
            raise
        finally:
            session.close()
    
    def init_database(self) -> None:
        """
        Initialize the database by creating all tables.
        
        This method creates all tables defined in the Base metadata.
        It's safe to call multiple times - existing tables won't be affected.
        """
        try:
            Base.metadata.create_all(self.engine)
            logger.info("Database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create database tables: {e}")
            raise
    
    def drop_all_tables(self) -> None:
        """
        Drop all tables from the database.
        
        WARNING: This will delete all data! Use only for testing or cleanup.
        """
        try:
            Base.metadata.drop_all(self.engine)
            logger.warning("All database tables dropped")
        except Exception as e:
            logger.error(f"Failed to drop database tables: {e}")
            raise
    
    def close(self) -> None:
        """
        Close the database engine and clean up resources.
        """
        if self._engine is not None:
            self._engine.dispose()
            self._engine = None
            self._session_factory = None
            logger.info("Database engine closed")


# Global database manager instance
_db_manager: Optional[DatabaseManager] = None


def get_database_manager(database_url: Optional[str] = None) -> DatabaseManager:
    """
    Get or create the global DatabaseManager instance.
    
    Args:
        database_url: Optional database URL. Only used on first call.
        
    Returns:
        DatabaseManager: The global database manager instance
    """
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager(database_url)
    return _db_manager


def get_engine(database_url: Optional[str] = None) -> Engine:
    """
    Get the SQLAlchemy engine.
    
    Args:
        database_url: Optional database URL
        
    Returns:
        Engine: SQLAlchemy engine instance
    """
    return get_database_manager(database_url).engine


@contextmanager
def get_session(database_url: Optional[str] = None) -> Generator[Session, None, None]:
    """
    Context manager for database sessions.
    
    Args:
        database_url: Optional database URL
        
    Yields:
        Session: SQLAlchemy session
        
    Example:
        with get_session() as session:
            session.add(obj)
            session.commit()
    """
    db_manager = get_database_manager(database_url)
    with db_manager.get_session() as session:
        yield session


def init_database(database_url: Optional[str] = None) -> None:
    """
    Initialize the database by creating all tables.
    
    Args:
        database_url: Optional database URL
    """
    get_database_manager(database_url).init_database()