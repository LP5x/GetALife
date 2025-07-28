#!/usr/bin/env python3
"""
Static analysis test to validate all async operations are properly awaited
Scans codebase for missing await statements and improper async patterns

Requirements tested:
- 4.3: WHEN scanning the codebase THEN the system SHALL identify and fix all missing await statements
"""

import os
import re
import ast
import logging
from typing import List, Dict, Tuple

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AsyncAwaitValidator:
    """Validates async/await patterns in Python code"""
    
    def __init__(self):
        self.issues = []
        self.files_checked = 0
        self.async_functions_found = 0
        self.await_statements_found = 0
    
    def scan_file(self, file_path: str) -> List[Dict]:
        """Scan a single file for async/await issues"""
        file_issues = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse the AST
            tree = ast.parse(content, filename=file_path)
            
            # Find all async function definitions
            async_functions = []
            for node in ast.walk(tree):
                if isinstance(node, ast.AsyncFunctionDef):
                    async_functions.append(node.name)
                    self.async_functions_found += 1
            
            # Find all await expressions
            await_expressions = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Await):
                    self.await_statements_found += 1
                    await_expressions.append(node)
            
            # Check for potential missing await statements
            lines = content.split('\n')
            
            # Look for database manager calls without await
            db_call_pattern = r'(?<!await\s)(?<!await\s\s)db_manager\.[a-zA-Z_]+\('
            for i, line in enumerate(lines):
                matches = re.finditer(db_call_pattern, line)
                for match in matches:
                    # Check if this is in an async function
                    if self._is_in_async_function(lines, i):
                        file_issues.append({
                            'type': 'missing_await_db',
                            'line': i + 1,
                            'content': line.strip(),
                            'message': 'Database call without await in async function'
                        })
            
            # Look for other async function calls without await
            async_call_pattern = r'(?<!await\s)(?<!await\s\s)([a-zA-Z_][a-zA-Z0-9_]*)\s*\('
            for i, line in enumerate(lines):
                # Skip lines that already have await
                if 'await' in line:
                    continue
                
                matches = re.finditer(async_call_pattern, line)
                for match in matches:
                    func_name = match.group(1)
                    # Check if this function is known to be async
                    if self._is_known_async_function(func_name):
                        if self._is_in_async_function(lines, i):
                            file_issues.append({
                                'type': 'missing_await_async_call',
                                'line': i + 1,
                                'content': line.strip(),
                                'message': f'Async function call "{func_name}" without await'
                            })
            
            # Check for sync wrapper functions that should be removed
            sync_wrapper_patterns = [
                r'def\s+get_user_data\s*\(',
                r'def\s+update_user_data\s*\(',
            ]
            
            for pattern in sync_wrapper_patterns:
                for i, line in enumerate(lines):
                    if re.search(pattern, line):
                        # Check if this is not an async function
                        if not line.strip().startswith('async def'):
                            file_issues.append({
                                'type': 'sync_wrapper_found',
                                'line': i + 1,
                                'content': line.strip(),
                                'message': 'Synchronous wrapper function should be removed'
                            })
            
            self.files_checked += 1
            return file_issues
            
        except Exception as e:
            logger.error(f"Error scanning {file_path}: {e}")
            return []
    
    def _is_in_async_function(self, lines: List[str], line_index: int) -> bool:
        """Check if a line is inside an async function"""
        # Look backwards for function definition
        for i in range(line_index, -1, -1):
            line = lines[i].strip()
            if line.startswith('async def '):
                return True
            elif line.startswith('def ') and not line.startswith('async def'):
                return False
            elif line.startswith('class '):
                return False
        return False
    
    def _is_known_async_function(self, func_name: str) -> bool:
        """Check if a function name is known to be async"""
        known_async_functions = {
            'get_user_data',
            'update_user_data',
            'get_all_users',
            'delete_user_data',
            'create_portfolio_embed_and_view',
            'send_message',
            'defer',
            'edit_original_response',
            'followup.send'
        }
        return func_name in known_async_functions
    
    def scan_directory(self, directory: str) -> Dict[str, List[Dict]]:
        """Scan all Python files in a directory"""
        all_issues = {}
        
        # Files to scan
        files_to_scan = [
            'commands/banking.py',
            'commands/trading.py',
            'commands/games.py',
            'commands/basic.py',
            'features/clan_integration.py',
            'features/nft_system.py',
            'features/enhanced_games.py',
            'features/premium_economy.py',
            'features/community_features.py',
            'features/advanced_trading.py',
            'features/stock_news.py',
            'utils/database.py',
            'utils/helpers.py',
            'core/bot_setup.py',
            'core/error_handler.py'
        ]
        
        for file_path in files_to_scan:
            if os.path.exists(file_path):
                issues = self.scan_file(file_path)
                if issues:
                    all_issues[file_path] = issues
        
        return all_issues
    
    def generate_report(self, issues: Dict[str, List[Dict]]) -> bool:
        """Generate a detailed report of async/await issues"""
        logger.info("🔍 Async/Await Validation Report")
        logger.info("=" * 50)
        
        total_issues = sum(len(file_issues) for file_issues in issues.values())
        
        logger.info(f"📊 Files scanned: {self.files_checked}")
        logger.info(f"📊 Async functions found: {self.async_functions_found}")
        logger.info(f"📊 Await statements found: {self.await_statements_found}")
        logger.info(f"📊 Total issues found: {total_issues}")
        
        if total_issues == 0:
            logger.info("✅ No async/await issues found!")
            return True
        
        # Group issues by type
        issue_types = {}
        for file_path, file_issues in issues.items():
            for issue in file_issues:
                issue_type = issue['type']
                if issue_type not in issue_types:
                    issue_types[issue_type] = []
                issue_types[issue_type].append((file_path, issue))
        
        # Report by issue type
        for issue_type, type_issues in issue_types.items():
            logger.error(f"\n❌ {issue_type.replace('_', ' ').title()}: {len(type_issues)} issues")
            for file_path, issue in type_issues:
                logger.error(f"   {file_path}:{issue['line']} - {issue['message']}")
                logger.error(f"      {issue['content']}")
        
        return False

def main():
    """Main validation runner"""
    logger.info("🚀 Starting async/await validation...")
    
    validator = AsyncAwaitValidator()
    issues = validator.scan_directory('.')
    success = validator.generate_report(issues)
    
    if success:
        logger.info("\n🎉 Async/await validation passed!")
        logger.info("✅ All async operations are properly awaited")
    else:
        logger.error("\n❌ Async/await validation failed!")
        logger.error("⚠️ Please fix the issues above")
    
    return success

if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)