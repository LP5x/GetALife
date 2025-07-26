#!/usr/bin/env python3
"""
Script to list all slash commands and prefix commands in the GetALife Discord bot codebase.
Provides a comprehensive overview of all available commands.
"""

import os
import re
from pathlib import Path

def extract_commands_from_file(file_path):
    """Extract both slash and prefix commands from a Python file."""
    slash_commands = []
    prefix_commands = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.split('\n')
        
        # Find slash commands (@bot.tree.command or @app_commands.command)
        slash_pattern = r'@(?:bot\.tree\.command|app_commands\.command)\s*\(\s*name\s*=\s*["\']([^"\']+)["\'](?:.*?description\s*=\s*["\']([^"\']*)["\'])?'
        slash_matches = re.finditer(slash_pattern, content, re.DOTALL)
        
        for match in slash_matches:
            name = match.group(1)
            description = match.group(2) if match.group(2) else "No description"
            slash_commands.append({
                'name': name,
                'description': description,
                'file': os.path.basename(file_path)
            })
        
        # Find prefix commands (@bot.command)
        prefix_pattern = r'@bot\.command\s*\(\s*(?:name\s*=\s*["\']([^"\']+)["\'])?(?:.*?aliases\s*=\s*\[([^\]]*)\])?'
        prefix_matches = re.finditer(prefix_pattern, content, re.DOTALL)
        
        for match in prefix_matches:
            # Find the function definition that follows
            start_pos = match.end()
            remaining_content = content[start_pos:]
            func_match = re.search(r'async\s+def\s+(\w+)', remaining_content)
            
            if func_match:
                func_name = func_match.group(1)
                name = match.group(1) if match.group(1) else func_name
                aliases_str = match.group(2) if match.group(2) else ""
                aliases = []
                if aliases_str:
                    aliases = [alias.strip().strip('"\'') for alias in aliases_str.split(',')]
                
                prefix_commands.append({
                    'name': name,
                    'function': func_name,
                    'aliases': aliases,
                    'file': os.path.basename(file_path)
                })
    
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
    
    return slash_commands, prefix_commands

def scan_directory(directory):
    """Scan directory for Python files and extract commands."""
    all_slash_commands = []
    all_prefix_commands = []
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                slash_cmds, prefix_cmds = extract_commands_from_file(file_path)
                all_slash_commands.extend(slash_cmds)
                all_prefix_commands.extend(prefix_cmds)
    
    return all_slash_commands, all_prefix_commands

def main():
    """Main function to list all commands."""
    print("=" * 80)
    print("GETALIFE DISCORD BOT - COMPLETE COMMAND INVENTORY")
    print("=" * 80)
    
    # Scan both commands and features directories
    directories_to_scan = ['commands', 'features']
    all_slash_commands = []
    all_prefix_commands = []
    
    for directory in directories_to_scan:
        if os.path.exists(directory):
            print(f"\nScanning {directory}/ directory...")
            slash_cmds, prefix_cmds = scan_directory(directory)
            all_slash_commands.extend(slash_cmds)
            all_prefix_commands.extend(prefix_cmds)
    
    # Display Slash Commands
    print("\n" + "=" * 80)
    print("SLASH COMMANDS (/) - App Commands")
    print("=" * 80)
    
    if all_slash_commands:
        # Sort by name
        all_slash_commands.sort(key=lambda x: x['name'].lower())
        
        print(f"\nTotal Slash Commands Found: {len(all_slash_commands)}")
        print("-" * 80)
        
        for i, cmd in enumerate(all_slash_commands, 1):
            print(f"{i:3d}. /{cmd['name']}")
            print(f"     Description: {cmd['description']}")
            print(f"     File: {cmd['file']}")
            print()
    else:
        print("No slash commands found.")
    
    # Display Prefix Commands
    print("\n" + "=" * 80)
    print("PREFIX COMMANDS - Traditional Commands")
    print("=" * 80)
    
    if all_prefix_commands:
        # Sort by name
        all_prefix_commands.sort(key=lambda x: x['name'].lower())
        
        print(f"\nTotal Prefix Commands Found: {len(all_prefix_commands)}")
        print("-" * 80)
        
        for i, cmd in enumerate(all_prefix_commands, 1):
            print(f"{i:3d}. {cmd['name']}")
            if cmd['aliases']:
                print(f"     Aliases: {', '.join(cmd['aliases'])}")
            print(f"     Function: {cmd['function']}")
            print(f"     File: {cmd['file']}")
            print()
    else:
        print("No prefix commands found.")
    
    # Summary
    print("\n" + "=" * 80)
    print("COMMAND SUMMARY")
    print("=" * 80)
    print(f"Total Slash Commands: {len(all_slash_commands)}")
    print(f"Total Prefix Commands: {len(all_prefix_commands)}")
    print(f"Grand Total Commands: {len(all_slash_commands) + len(all_prefix_commands)}")
    
    # Files with commands
    files_with_commands = set()
    for cmd in all_slash_commands + all_prefix_commands:
        files_with_commands.add(cmd['file'])
    
    print(f"Files containing commands: {len(files_with_commands)}")
    print("Files:", ", ".join(sorted(files_with_commands)))
    
    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    main()
