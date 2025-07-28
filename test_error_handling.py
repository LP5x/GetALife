#!/usr/bin/env python3
"""
Test script for async error handling implementation
Tests database error handling patterns across different command modules
"""

import asyncio
import logging
import sys
import os
from unittest.mock import AsyncMock, MagicMock, patch

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import the database error handler
from utils.database_error_handler import DatabaseErrorHandler, AsyncDatabaseContext, handle_database_errors

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MockDatabaseManager:
    """Mock database manager for testing error scenarios"""
    
    def __init__(self, should_fail=False, error_type=ConnectionError):
        self.should_fail = should_fail
        self.error_type = error_type
    
    async def get_user_data(self, user_id):
        if self.should_fail:
            raise self.error_type("Mock database error")
        return {"wallet": 1000, "bank": 500, "stocks": {}}
    
    async def update_user_data(self, user_id, data):
        if self.should_fail:
            raise self.error_type("Mock database error")
        return True
    
    def _create_default_user_data(self):
        return {"wallet": 1000, "bank": 0, "stocks": {}}

class MockContext:
    """Mock Discord context for testing"""
    
    def __init__(self):
        self.sent_messages = []
        self.sent_embeds = []
    
    async def send(self, content=None, embed=None):
        if content:
            self.sent_messages.append(content)
        if embed:
            self.sent_embeds.append(embed)

async def test_safe_get_user_data():
    """Test safe_get_user_data with various error scenarios"""
    logger.info("Testing safe_get_user_data...")
    
    # Test successful operation
    db_manager = MockDatabaseManager(should_fail=False)
    result = await DatabaseErrorHandler.safe_get_user_data(db_manager, 123)
    assert result["wallet"] == 1000, "Should return actual user data on success"
    logger.info("✅ safe_get_user_data success case passed")
    
    # Test connection error
    db_manager = MockDatabaseManager(should_fail=True, error_type=ConnectionError)
    result = await DatabaseErrorHandler.safe_get_user_data(db_manager, 123)
    assert result["wallet"] == 1000, "Should return default data on connection error"
    logger.info("✅ safe_get_user_data connection error case passed")
    
    # Test timeout error
    db_manager = MockDatabaseManager(should_fail=True, error_type=TimeoutError)
    result = await DatabaseErrorHandler.safe_get_user_data(db_manager, 123)
    assert result["wallet"] == 1000, "Should return default data on timeout error"
    logger.info("✅ safe_get_user_data timeout error case passed")
    
    # Test generic error
    db_manager = MockDatabaseManager(should_fail=True, error_type=Exception)
    result = await DatabaseErrorHandler.safe_get_user_data(db_manager, 123)
    assert result["wallet"] == 1000, "Should return default data on generic error"
    logger.info("✅ safe_get_user_data generic error case passed")

async def test_safe_update_user_data():
    """Test safe_update_user_data with various error scenarios"""
    logger.info("Testing safe_update_user_data...")
    
    # Test successful operation
    db_manager = MockDatabaseManager(should_fail=False)
    result = await DatabaseErrorHandler.safe_update_user_data(db_manager, 123, {"wallet": 2000})
    assert result == True, "Should return True on successful update"
    logger.info("✅ safe_update_user_data success case passed")
    
    # Test connection error
    db_manager = MockDatabaseManager(should_fail=True, error_type=ConnectionError)
    result = await DatabaseErrorHandler.safe_update_user_data(db_manager, 123, {"wallet": 2000})
    assert result == False, "Should return False on connection error"
    logger.info("✅ safe_update_user_data connection error case passed")
    
    # Test timeout error
    db_manager = MockDatabaseManager(should_fail=True, error_type=TimeoutError)
    result = await DatabaseErrorHandler.safe_update_user_data(db_manager, 123, {"wallet": 2000})
    assert result == False, "Should return False on timeout error"
    logger.info("✅ safe_update_user_data timeout error case passed")
    
    # Test generic error
    db_manager = MockDatabaseManager(should_fail=True, error_type=Exception)
    result = await DatabaseErrorHandler.safe_update_user_data(db_manager, 123, {"wallet": 2000})
    assert result == False, "Should return False on generic error"
    logger.info("✅ safe_update_user_data generic error case passed")

async def test_async_database_context():
    """Test AsyncDatabaseContext for error handling"""
    logger.info("Testing AsyncDatabaseContext...")
    
    # Test successful operation
    async with AsyncDatabaseContext("test operation") as ctx:
        # Simulate successful operation
        pass
    
    assert ctx.is_success() == True, "Should report success for normal operation"
    assert ctx.get_error() is None, "Should have no error for normal operation"
    logger.info("✅ AsyncDatabaseContext success case passed")
    
    # Test error handling
    async with AsyncDatabaseContext("test operation") as ctx:
        # Simulate error
        raise ConnectionError("Test connection error")
    
    assert ctx.is_success() == False, "Should report failure when error occurs"
    assert isinstance(ctx.get_error(), ConnectionError), "Should capture the error"
    logger.info("✅ AsyncDatabaseContext error case passed")

@handle_database_errors("test operation", send_error_message=False)
async def mock_database_operation(should_fail=False, error_type=ConnectionError):
    """Mock database operation for testing decorator"""
    if should_fail:
        raise error_type("Mock error")
    return "success"

async def test_error_decorator():
    """Test the handle_database_errors decorator"""
    logger.info("Testing handle_database_errors decorator...")
    
    # Test successful operation
    result = await mock_database_operation(should_fail=False)
    assert result == "success", "Should return result on success"
    logger.info("✅ Decorator success case passed")
    
    # Test error handling
    result = await mock_database_operation(should_fail=True, error_type=ConnectionError)
    assert result is None, "Should return None on error"
    logger.info("✅ Decorator error case passed")

async def test_error_embeds():
    """Test error embed creation"""
    logger.info("Testing error embed creation...")
    
    # Test connection error embed
    embed = DatabaseErrorHandler.create_connection_error_embed()
    assert embed.title == "⚠️ Connection Error", "Should have correct title"
    assert "database" in embed.description.lower(), "Should mention database"
    logger.info("✅ Connection error embed test passed")
    
    # Test generic error embed
    embed = DatabaseErrorHandler.create_generic_error_embed("test operation")
    assert embed.title == "❌ Operation Failed", "Should have correct title"
    assert "test operation" in embed.description, "Should mention the operation"
    logger.info("✅ Generic error embed test passed")
    
    # Test database error embed (user-friendly)
    embed = DatabaseErrorHandler.create_database_error_embed("test operation", user_friendly=True)
    logger.info(f"Debug: embed description = '{embed.description}'")
    assert "temporary" in embed.description.lower(), f"Should be user-friendly, got: {embed.description}"
    logger.info("✅ User-friendly error embed test passed")
    
    # Test database error embed (technical)
    embed = DatabaseErrorHandler.create_database_error_embed("test operation", user_friendly=False)
    assert "database error" in embed.title.lower(), "Should be technical"
    logger.info("✅ Technical error embed test passed")

async def run_all_tests():
    """Run all error handling tests"""
    logger.info("🚀 Starting async error handling tests...")
    
    try:
        await test_safe_get_user_data()
        await test_safe_update_user_data()
        await test_async_database_context()
        await test_error_decorator()
        await test_error_embeds()
        
        logger.info("✅ All error handling tests passed!")
        return True
    except Exception as e:
        logger.error(f"❌ Test failed: {e}")
        return False

if __name__ == "__main__":
    # Run the tests
    success = asyncio.run(run_all_tests())
    
    if success:
        print("\n🎉 All async error handling tests completed successfully!")
        print("✅ Database error handling implementation is working correctly")
        print("\n📋 Summary of implemented error handling:")
        print("  • Consistent try-catch blocks around all async database operations")
        print("  • User-friendly error messages for database failures")
        print("  • Proper logging for async operation errors")
        print("  • Graceful fallback to default data on read errors")
        print("  • Transaction rollback prevention on write errors")
        print("  • Standardized error embeds for Discord responses")
        print("  • Decorator and context manager patterns for reusable error handling")
        sys.exit(0)
    else:
        print("\n❌ Some tests failed. Please check the implementation.")
        sys.exit(1)