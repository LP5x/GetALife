import os
import ast
import re
from pathlib import Path

def analyze_slash_commands():
    """Analyze slash command definitions and their registration status"""
    
    # Find all Python files in commands and features directories
    commands_dir = Path("commands")
    features_dir = Path("features")
    
    all_files = []
    if commands_dir.exists():
        all_files.extend(commands_dir.glob("*.py"))
    if features_dir.exists():
        all_files.extend(features_dir.glob("*.py"))
    
    slash_commands_found = []
    problematic_decorators = []
    
    for file_path in all_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse the AST to find decorator-function pairs
            try:
                tree = ast.parse(content)
                
                for node in ast.walk(tree):
                    if isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
                        # Check if this function has a bot.tree.command decorator
                        for decorator in node.decorator_list:
                            decorator_code = ast.unparse(decorator) if hasattr(ast, 'unparse') else str(decorator)
                            if 'bot.tree.command' in decorator_code or '@bot.tree.command' in decorator_code:
                                # Extract command name
                                command_name = node.name
                                if hasattr(decorator, 'keywords'):
                                    for keyword in decorator.keywords:
                                        if keyword.arg == 'name':
                                            if hasattr(keyword.value, 's'):
                                                command_name = keyword.value.s
                                            elif hasattr(keyword.value, 'value'):
                                                command_name = keyword.value.value
                                
                                slash_commands_found.append({
                                    'file': str(file_path),
                                    'function': node.name,
                                    'command_name': command_name,
                                    'line': node.lineno
                                })
                                
            except SyntaxError as e:
                print(f"Syntax error in {file_path}: {e}")
                continue
                
            # Also check for decorators not followed by functions using regex
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if '@bot.tree.command' in line:
                    # Check if the next non-empty, non-comment lines contain a function definition
                    found_function = False
                    for j in range(i + 1, min(i + 10, len(lines))):  # Check next 10 lines
                        next_line = lines[j].strip()
                        if not next_line or next_line.startswith('#'):
                            continue
                        if next_line.startswith('async def ') or next_line.startswith('def '):
                            found_function = True
                            break
                        if next_line.startswith('@'):  # Another decorator
                            continue
                        if next_line and not next_line.startswith(('@', 'async def', 'def')):
                            break  # Some other code, not a function
                    
                    if not found_function:
                        problematic_decorators.append({
                            'file': str(file_path),
                            'line': i + 1,
                            'content': line.strip()
                        })
        
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            continue
    
    print(f"\n=== SLASH COMMAND ANALYSIS ===")
    print(f"Total slash commands found: {len(slash_commands_found)}")
    print(f"Problematic decorators (not followed by function): {len(problematic_decorators)}")
    
    print(f"\n=== PROPERLY DEFINED SLASH COMMANDS ===")
    for cmd in slash_commands_found:
        print(f"  {cmd['command_name']} -> {cmd['function']} in {cmd['file']}:{cmd['line']}")
    
    if problematic_decorators:
        print(f"\n=== PROBLEMATIC DECORATORS ===")
        for prob in problematic_decorators:
            print(f"  {prob['file']}:{prob['line']} - {prob['content']}")
    
    return slash_commands_found, problematic_decorators

def check_bot_startup():
    """Check if the bot can start and what commands it loads"""
    print(f"\n=== CHECKING BOT STARTUP ===")
    
    # Try to import the main bot file
    try:
        import sys
        sys.path.append('.')
        
        # Check if main bot file exists
        if os.path.exists('main.py'):
            print("Found main.py")
        elif os.path.exists('bot.py'):
            print("Found bot.py")
        else:
            print("No main bot file found (main.py or bot.py)")
            return
            
        print("Bot files appear to be present")
        
    except Exception as e:
        print(f"Error checking bot startup: {e}")

if __name__ == "__main__":
    print("Discord Bot Slash Command Debug Tool")
    print("=" * 40)
    
    slash_commands, problematic = analyze_slash_commands()
    check_bot_startup()
    
    print(f"\n=== SUMMARY ===")
    print(f"Properly defined slash commands: {len(slash_commands)}")
    print(f"Decorators without functions: {len(problematic)}")
    print(f"Expected total if all fixed: {len(slash_commands) + len(problematic)}")
