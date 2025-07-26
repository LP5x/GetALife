import os
import re
import ast
import inspect

def analyze_slash_commands():
    """Analyze all slash commands for potential sync issues"""
    
    issues = []
    all_commands = []
    
    # Directories to search
    search_dirs = ['commands', 'features']
    
    for directory in search_dirs:
        if not os.path.exists(directory):
            continue
            
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.endswith('.py'):
                    file_path = os.path.join(root, file)
                    analyze_file(file_path, issues, all_commands)
    
    print(f"=== SLASH COMMAND SYNC ANALYSIS ===")
    print(f"Total slash commands found: {len(all_commands)}")
    print(f"Potential issues found: {len(issues)}")
    print()
    
    if issues:
        print("=== IDENTIFIED ISSUES ===")
        for i, issue in enumerate(issues, 1):
            print(f"{i}. {issue}")
        print()
    
    # Group commands by file
    by_file = {}
    for cmd in all_commands:
        file_name = cmd['file']
        if file_name not in by_file:
            by_file[file_name] = []
        by_file[file_name].append(cmd)
    
    print("=== COMMANDS BY FILE ===")
    for file_name, commands in sorted(by_file.items()):
        print(f"\n{file_name}: {len(commands)} commands")
        for cmd in commands:
            status = "⚠️ ISSUE" if cmd.get('has_issue') else "✅ OK"
            print(f"  - {cmd['name']} {status}")
            if cmd.get('issue_details'):
                print(f"    Issue: {cmd['issue_details']}")

def analyze_file(file_path, issues, all_commands):
    """Analyze a single Python file for slash command issues"""
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        issues.append(f"Could not read {file_path}: {e}")
        return
    
    # Find all @bot.tree.command decorators
    tree_pattern = r'@bot\.tree\.command\([^)]*\)'
    tree_matches = re.finditer(tree_pattern, content, re.MULTILINE | re.DOTALL)
    
    lines = content.split('\n')
    
    for match in tree_matches:
        # Find the line number
        start_pos = match.start()
        line_num = content[:start_pos].count('\n') + 1
        
        # Extract command info
        decorator_text = match.group(0)
        
        # Find the function definition that follows
        func_start = match.end()
        remaining_content = content[func_start:]
        
        # Look for the next function definition
        func_match = re.search(r'\nasync def (\w+)\s*\(([^)]*)\):', remaining_content)
        if not func_match:
            issues.append(f"{file_path}:{line_num} - No function found after @bot.tree.command decorator")
            continue
        
        func_name = func_match.group(1)
        func_params = func_match.group(2)
        
        cmd_info = {
            'name': func_name,
            'file': os.path.basename(file_path),
            'line': line_num,
            'decorator': decorator_text,
            'params': func_params,
            'has_issue': False,
            'issue_details': None
        }
        
        # Check for common issues
        issues_found = check_command_issues(cmd_info, decorator_text, func_params, lines, line_num)
        
        if issues_found:
            cmd_info['has_issue'] = True
            cmd_info['issue_details'] = '; '.join(issues_found)
            for issue in issues_found:
                issues.append(f"{file_path}:{line_num} ({func_name}) - {issue}")
        
        all_commands.append(cmd_info)

def check_command_issues(cmd_info, decorator_text, func_params, lines, line_num):
    """Check for common issues that prevent slash command registration"""
    
    issues_found = []
    
    # 1. Check for missing interaction parameter
    if 'interaction' not in func_params and 'ctx' not in func_params:
        issues_found.append("Missing interaction parameter")
    
    # 2. Check for malformed decorator syntax
    if not re.search(r'name\s*=\s*["\'][\w_]+["\']', decorator_text) and '()' not in decorator_text:
        # If no explicit name and not empty parentheses, might be an issue
        if not decorator_text.strip().endswith('()'):
            issues_found.append("Potentially malformed decorator syntax")
    
    # 3. Check for duplicate quotes or syntax issues in decorator
    quote_count = decorator_text.count('"') + decorator_text.count("'")
    if quote_count % 2 != 0:
        issues_found.append("Unmatched quotes in decorator")
    
    # 4. Check for admin-only commands (these might not sync globally)
    if 'guild_ids' in decorator_text or 'guilds' in decorator_text:
        issues_found.append("Guild-specific command (may not sync globally)")
    
    # 5. Look for conditional registration patterns
    context_lines = []
    start_idx = max(0, line_num - 5)
    end_idx = min(len(lines), line_num + 10)
    context_lines = lines[start_idx:end_idx]
    context = '\n'.join(context_lines)
    
    if 'if ' in context and ('admin' in context.lower() or 'owner' in context.lower()):
        issues_found.append("Potentially conditional registration")
    
    # 6. Check for async/await issues
    if 'async def' not in context:
        issues_found.append("Function may not be async")
    
    return issues_found

if __name__ == "__main__":
    analyze_slash_commands()
