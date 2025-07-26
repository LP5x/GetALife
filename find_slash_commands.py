import os
import re

def find_slash_commands():
    slash_commands = []
    
    # Search patterns for slash commands
    patterns = [
        r'@bot\.tree\.command\(name=["\']([^"\']+)["\']',
        r'@app_commands\.command\(name=["\']([^"\']+)["\']',
    ]
    
    # Also look for description patterns
    desc_patterns = [
        r'@bot\.tree\.command\(name=["\']([^"\']+)["\'][^)]*description=["\']([^"\']+)["\']',
        r'@app_commands\.command\(name=["\']([^"\']+)["\'][^)]*description=["\']([^"\']+)["\']',
    ]
    
    # Search in commands directory
    commands_dir = 'commands'
    if os.path.exists(commands_dir):
        for filename in os.listdir(commands_dir):
            if filename.endswith('.py'):
                filepath = os.path.join(commands_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        
                        # First try to find commands with descriptions
                        found_with_desc = set()
                        for pattern in desc_patterns:
                            matches = re.findall(pattern, content, re.MULTILINE | re.DOTALL)
                            for match in matches:
                                cmd_name = match[0]
                                desc = match[1]
                                slash_commands.append((cmd_name, desc, filepath))
                                found_with_desc.add(cmd_name)
                        
                        # Then find commands without descriptions
                        for pattern in patterns:
                            matches = re.findall(pattern, content, re.MULTILINE)
                            for cmd_name in matches:
                                if cmd_name not in found_with_desc:
                                    slash_commands.append((cmd_name, 'No description', filepath))
                                    found_with_desc.add(cmd_name)
                                    
                except Exception as e:
                    print(f'Error reading {filepath}: {e}')
    
    # Search in features directory
    features_dir = 'features'
    if os.path.exists(features_dir):
        for filename in os.listdir(features_dir):
            if filename.endswith('.py'):
                filepath = os.path.join(features_dir, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        
                        # First try to find commands with descriptions
                        found_with_desc = set()
                        for pattern in desc_patterns:
                            matches = re.findall(pattern, content, re.MULTILINE | re.DOTALL)
                            for match in matches:
                                cmd_name = match[0]
                                desc = match[1]
                                slash_commands.append((cmd_name, desc, filepath))
                                found_with_desc.add(cmd_name)
                        
                        # Then find commands without descriptions
                        for pattern in patterns:
                            matches = re.findall(pattern, content, re.MULTILINE)
                            for cmd_name in matches:
                                if cmd_name not in found_with_desc:
                                    slash_commands.append((cmd_name, 'No description', filepath))
                                    found_with_desc.add(cmd_name)
                                    
                except Exception as e:
                    print(f'Error reading {filepath}: {e}')
    
    return slash_commands

# Find all slash commands
commands = find_slash_commands()

# Remove duplicates (keep first occurrence)
seen = set()
unique_commands = []
for cmd, desc, filepath in commands:
    if cmd not in seen:
        unique_commands.append((cmd, desc, filepath))
        seen.add(cmd)

# Sort by command name
unique_commands.sort(key=lambda x: x[0])

print(f'Found {len(unique_commands)} unique slash commands:')
print('=' * 80)

# Group by file
from collections import defaultdict
by_file = defaultdict(list)
for cmd, desc, filepath in unique_commands:
    by_file[filepath].append((cmd, desc))

for filepath in sorted(by_file.keys()):
    print(f'\n{filepath}:')
    for cmd, desc in sorted(by_file[filepath]):
        print(f'  /{cmd} - {desc[:60]}{"..." if len(desc) > 60 else ""}')

print(f'\nTotal unique slash commands found: {len(unique_commands)}')

# Also count by category
commands_count = len([c for c in unique_commands if c[2].startswith('commands')])
features_count = len([c for c in unique_commands if c[2].startswith('features')])

print(f'Commands directory: {commands_count}')
print(f'Features directory: {features_count}')
