"""
Database configuration for GetAlife Discord Bot
Handles Firebase initialization and connection setup
"""

import firebase_admin
from firebase_admin import credentials, db
from functools import lru_cache
import logging
import os

from .settings import FIREBASE_DATABASE_URL, FIREBASE_CREDENTIALS_FILE

logger = logging.getLogger(__name__)

def initialize_firebase():
    """Initialize Firebase connection if not already initialized"""
    try:
        if not firebase_admin._apps:
            # Check if credentials file exists
            if not os.path.exists(FIREBASE_CREDENTIALS_FILE):
                logger.error(f"Firebase credentials file not found: {FIREBASE_CREDENTIALS_FILE}")
                raise FileNotFoundError(f"Firebase credentials file not found: {FIREBASE_CREDENTIALS_FILE}")
            
            # Initialize Firebase
            cred = credentials.Certificate(FIREBASE_CREDENTIALS_FILE)
            firebase_admin.initialize_app(cred, {
                "databaseURL": FIREBASE_DATABASE_URL
            })
            logger.info("Firebase initialized successfully")
        else:
            logger.info("Firebase already initialized")
            
    except Exception as e:
        logger.error(f"Failed to initialize Firebase: {e}")
        raise

@lru_cache(maxsize=1)
def get_db_reference():
    """Get cached database reference"""
    try:
        initialize_firebase()
        return db.reference()
    except Exception as e:
        logger.error(f"Failed to get database reference: {e}")
        raise

def get_database():
    """Get database instance with error handling"""
    try:
        initialize_firebase()
        # Return the firebase_admin.db module instead of a reference
        return firebase_admin.db
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        return None

# Database connection test
def test_database_connection():
    """Test database connection"""
    try:
        database = get_database()
        if database:
            # Try a simple read operation
            ref = database.reference('/')
            ref.get()
            logger.info("Database connection test successful")
            return True
    except Exception as e:
        logger.error(f"Database connection test failed: {e}")
    return False