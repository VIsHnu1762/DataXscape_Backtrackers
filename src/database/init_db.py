"""
Database Initialization and Management
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
import yaml
from pathlib import Path
from loguru import logger

from .models import Base


class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self, config_path: str = None):
        """
        Initialize database manager
        
        Args:
            config_path: Path to configuration file
        """
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"
        
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.db_config = self.config['database']
        self.engine = None
        self.SessionLocal = None
        
    def get_database_url(self) -> str:
        """Generate database URL from configuration"""
        db_type = self.db_config['type']
        
        if db_type == 'sqlite':
            db_path = Path(self.db_config['sqlite_path'])
            db_path.parent.mkdir(parents=True, exist_ok=True)
            return f"sqlite:///{db_path}"
        
        elif db_type == 'postgresql':
            pg_config = self.db_config['postgresql']
            password = os.getenv('DB_PASSWORD', pg_config.get('password', ''))
            return (
                f"postgresql://{pg_config['user']}:{password}@"
                f"{pg_config['host']}:{pg_config['port']}/{pg_config['database']}"
            )
        
        else:
            raise ValueError(f"Unsupported database type: {db_type}")
    
    def initialize_database(self, drop_existing: bool = False):
        """
        Create database and tables
        
        Args:
            drop_existing: If True, drop existing tables before creating
        """
        database_url = self.get_database_url()
        logger.info(f"Initializing database: {database_url}")
        
        # Create engine
        if self.db_config['type'] == 'sqlite':
            self.engine = create_engine(
                database_url,
                connect_args={"check_same_thread": False},
                poolclass=StaticPool
            )
        else:
            self.engine = create_engine(database_url, pool_pre_ping=True)
        
        # Create session factory
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
        
        # Create tables
        if drop_existing:
            logger.warning("Dropping existing tables...")
            Base.metadata.drop_all(bind=self.engine)
        
        logger.info("Creating tables...")
        Base.metadata.create_all(bind=self.engine)
        logger.success("Database initialized successfully")
    
    def get_session(self) -> Session:
        """Get a new database session"""
        if self.SessionLocal is None:
            raise RuntimeError("Database not initialized. Call initialize_database() first.")
        return self.SessionLocal()
    
    def close(self):
        """Close database connection"""
        if self.engine:
            self.engine.dispose()
            logger.info("Database connection closed")


def get_db_manager(config_path: str = None) -> DatabaseManager:
    """Factory function to get database manager instance"""
    return DatabaseManager(config_path)


if __name__ == "__main__":
    """Run this script to initialize the database"""
    import sys
    
    # Setup logging
    logger.remove()
    logger.add(sys.stderr, level="INFO")
    logger.add("logs/database_init.log", rotation="10 MB", level="DEBUG")
    
    # Initialize database
    db_manager = get_db_manager()
    
    # Ask for confirmation if dropping existing
    drop = input("Drop existing tables? (yes/no): ").strip().lower() == 'yes'
    
    db_manager.initialize_database(drop_existing=drop)
    
    # Test connection
    session = db_manager.get_session()
    logger.info("Database connection test successful")
    session.close()
    db_manager.close()
    
    print("\n✅ Database initialized successfully!")
    print(f"📁 Database location: {db_manager.get_database_url()}")
