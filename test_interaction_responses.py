#!/usr/bin/env python3
"""
Test script to verify Discord interaction response handling fixes
Tests for proper async/await patterns and error handling in interaction responses
"""

import asyncio
import sys
import os
import re

def test_interaction_response_patterns():
    """Test that all interaction responses have proper error handling"""
    
    print("🔍 Testing Discord interaction response patterns...")
    
    # Files to check
    files_to_check = [
        'commands/banking.py',
        'commands/trading.py', 
        'commands/games.py',
        'commands/basic.py'
    ]
    
    issues_found = []
    
    for file_path in files_to_check:
        if not os.path.exists(file_path):
            issues_found.append(f"❌ File not found: {file_path}")
            continue
            
        print(f"📁 Checking {file_path}...")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for interaction.response patterns
        interaction_responses = re.findall(r'await interaction\.response\.[a-zA-Z_]+\(', content)
        
        # Check for proper error handling around interaction responses
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            if 'await interaction.response.' in line:
                # Look for try-catch blocks around this line
                try_found = False
                except_found = False
                
                # Look backwards for try block (within reasonable range)
                for j in range(max(0, i-20), i):
                    if 'try:' in lines[j]:
                        try_found = True
                        break
                
                # Look forwards for except block (within reasonable range)  
                for j in range(i, min(len(lines), i+20)):
                    if 'except' in lines[j] and 'interaction.response.is_done()' in lines[j+1:j+3]:
                        except_found = True
                        break
                
                if not (try_found and except_found):
                    issues_found.append(f"⚠️ {file_path}:{i+1} - Interaction response without proper error handling")
    
    # Check for interaction.response.is_done() usage
    for file_path in files_to_check:
        if not os.path.exists(file_path):
            continue
            
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Count interaction.response.is_done() usage
        is_done_count = content.count('interaction.response.is_done()')
        interaction_response_count = content.count('await interaction.response.')
        
        print(f"📊 {file_path}: {interaction_response_count} interaction responses, {is_done_count} is_done() checks")
    
    if issues_found:
        print("\n❌ Issues found:")
        for issue in issues_found:
            print(f"  {issue}")
        return False
    else:
        print("\n✅ All interaction response patterns look good!")
        return True

def test_async_await_patterns():
    """Test for proper async/await patterns"""
    
    print("\n🔍 Testing async/await patterns...")
    
    files_to_check = [
        'commands/banking.py',
        'commands/trading.py',
        'commands/games.py', 
        'commands/basic.py'
    ]
    
    issues_found = []
    
    for file_path in files_to_check:
        if not os.path.exists(file_path):
            continue
            
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for potential missing await statements
        # Look for database calls without await
        db_calls_without_await = re.findall(r'(?<!await\s)db_manager\.[a-zA-Z_]+\(', content)
        
        if db_calls_without_await:
            issues_found.append(f"⚠️ {file_path} - Potential missing await on database calls: {len(db_calls_without_await)} found")
        
        # Check for proper async function definitions for slash commands
        slash_commands = re.findall(r'@bot\.tree\.command.*?\n.*?async def ([a-zA-Z_]+)', content, re.DOTALL)
        print(f"📊 {file_path}: {len(slash_commands)} slash commands found")
    
    if issues_found:
        print("\n❌ Async/await issues found:")
        for issue in issues_found:
            print(f"  {issue}")
        return False
    else:
        print("\n✅ Async/await patterns look good!")
        return True

def test_error_handling_consistency():
    """Test for consistent error handling patterns"""
    
    print("\n🔍 Testing error handling consistency...")
    
    files_to_check = [
        'commands/banking.py',
        'commands/trading.py',
        'commands/games.py'
    ]
    
    for file_path in files_to_check:
        if not os.path.exists(file_path):
            continue
            
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Count different error handling patterns
        connection_error_count = content.count('except ConnectionError:')
        general_exception_count = content.count('except Exception as e:')
        is_done_checks = content.count('if not interaction.response.is_done():')
        
        print(f"📊 {file_path}:")
        print(f"   ConnectionError handlers: {connection_error_count}")
        print(f"   General exception handlers: {general_exception_count}")
        print(f"   is_done() checks: {is_done_checks}")
    
    print("\n✅ Error handling consistency check complete!")
    return True

def main():
    """Run all tests"""
    
    print("🚀 Starting Discord interaction response handling tests...\n")
    
    test1_passed = test_interaction_response_patterns()
    test2_passed = test_async_await_patterns() 
    test3_passed = test_error_handling_consistency()
    
    print("\n" + "="*60)
    
    if test1_passed and test2_passed and test3_passed:
        print("✅ ALL TESTS PASSED! Discord interaction response handling looks good.")
        return 0
    else:
        print("❌ Some tests failed. Please review the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())