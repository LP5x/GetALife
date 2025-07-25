import os
import re
import ast

def extract_command_info(file_path):
    """Extract detailed command information from a Python file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        return [], []
    
    prefix_commands = []
    slash_commands = []
    
    # Find all @bot.command decorators with their details
    prefix_pattern = r'@bot\.command\([^)]*\)'
    prefix_matches = re.finditer(prefix_pattern, content, re.MULTILINE | re.DOTALL)
    
    for match in prefix_matches:
        decorator = match.group(0)
        start_pos = match.end()
        
        # Extract function name
        func_match = re.search(r'async def (\w+)', content[start_pos:start_pos+200])
        if func_match:
            func_name = func_match.group(1)
            
            # Extract name and aliases from decorator
            name_match = re.search(r'name=["\']([^"\']+)["\']', decorator)
            aliases_match = re.search(r'aliases=\[([^\]]+)\]', decorator)
            
            cmd_name = name_match.group(1) if name_match else func_name
            aliases = []
            if aliases_match:
                alias_content = aliases_match.group(1)
                aliases = [alias.strip('\'"') for alias in re.findall(r'["\']([^"\']+)["\']', alias_content)]
            
            prefix_commands.append({
                'name': cmd_name,
                'function': func_name,
                'aliases': aliases,
                'file': file_path
            })
    
    # Find all @bot.tree.command decorators
    slash_pattern = r'@bot\.tree\.command\([^)]*\)'
    slash_matches = re.finditer(slash_pattern, content, re.MULTILINE | re.DOTALL)
    
    for match in slash_matches:
        decorator = match.group(0)
        start_pos = match.end()
        
        # Extract function name
        func_match = re.search(r'async def (\w+)', content[start_pos:start_pos+200])
        if func_match:
            func_name = func_match.group(1)
            
            # Extract name from decorator
            name_match = re.search(r'name=["\']([^"\']+)["\']', decorator)
            cmd_name = name_match.group(1) if name_match else func_name
            
            slash_commands.append({
                'name': cmd_name,
                'function': func_name,
                'file': file_path
            })
    
    return prefix_commands, slash_commands

def main():
    all_prefix_commands = []
    all_slash_commands = []
    
    # Scan all Python files
    for root, dirs, files in os.walk('.'):
        # Skip certain directories
        if any(skip in root for skip in ['.git', '__pycache__', 'backups', 'venv', '.env']):
            continue
            
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                prefix_cmds, slash_cmds = extract_command_info(file_path)
                all_prefix_commands.extend(prefix_cmds)
                all_slash_commands.extend(slash_cmds)
    
    # Create sets of command names for comparison
    prefix_names = set()
    slash_names = set()
    
    # Build comprehensive lists including aliases
    for cmd in all_prefix_commands:
        prefix_names.add(cmd['name'])
        prefix_names.update(cmd['aliases'])
    
    for cmd in all_slash_commands:
        slash_names.add(cmd['name'])
    
    print(f"Total prefix commands (including aliases): {len(prefix_names)}")
    print(f"Total slash commands: {len(slash_names)}")
    print(f"Commands only in prefix: {len(prefix_names - slash_names)}")
    print(f"Commands only in slash: {len(slash_names - prefix_names)}")
    
    # Find unique prefix commands (not aliases of existing slash commands)
    unique_prefix_only = []
    
    for cmd in all_prefix_commands:
        # Check if this command or any of its aliases exist as slash commands
        has_slash_version = cmd['name'] in slash_names or any(alias in slash_names for alias in cmd['aliases'])
        
        if not has_slash_version:
            unique_prefix_only.append(cmd)
    
    print(f"\n=== UNIQUE PREFIX COMMANDS NEEDING SLASH VERSIONS ===")
    print(f"Total: {len(unique_prefix_only)}")
    
    # Group by file for easier processing
    by_file = {}
    for cmd in unique_prefix_only:
        file_path = cmd['file']
        if file_path not in by_file:
            by_file[file_path] = []
        by_file[file_path].append(cmd)
    
    for file_path, commands in sorted(by_file.items()):
        print(f"\n--- {file_path} ---")
        for cmd in commands:
            aliases_str = f" (aliases: {', '.join(cmd['aliases'])})" if cmd['aliases'] else ""
            print(f"  - {cmd['name']}{aliases_str} [{cmd['function']}]")
    
    # Also show which slash commands might be failing to sync
    print(f"\n=== SLASH COMMANDS THAT MIGHT BE FAILING TO SYNC ===")
    print("(These have @bot.tree.command but may have issues)")
    
    # Look for potential issues in slash commands
    problematic_slash = []
    for cmd in all_slash_commands:
        # Check for common issues that might prevent syncing
        file_path = cmd['file']
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Find the function definition
            func_pattern = f"async def {cmd['function']}\\("
            func_match = re.search(func_pattern, content)
            if func_match:
                # Extract the function definition (next ~20 lines)
                start = func_match.start()
                lines = content[start:].split('\n')[:20]
                func_def = '\n'.join(lines)
                
                # Check for potential issues
                issues = []
                if 'interaction: discord.Interaction' not in func_def:
                    issues.append("Missing interaction parameter")
                if '@app_commands.describe' not in content[start-500:start+500]:
                    # This is just a warning, not necessarily an error
                    pass
                
                if issues:
                    problematic_slash.append({
                        'name': cmd['name'],
                        'function': cmd['function'],
                        'file': file_path,
                        'issues': issues
                    })
        except Exception as e:
            problematic_slash.append({
                'name': cmd['name'],
                'function': cmd['function'],
                'file': file_path,
                'issues': [f"File read error: {e}"]
            })
    
    for cmd in problematic_slash:
        print(f"  - {cmd['name']} [{cmd['function']}] in {cmd['file']}")
        for issue in cmd['issues']:
            print(f"    Issue: {issue}")

if __name__ == "__main__":
    main()
