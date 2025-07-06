"""
Cleanup and Merge Script for GetAlife Bot
This script identifies and removes unnecessary duplicate files after merging their functionality into bot.py
"""

import os
import shutil
from datetime import datetime

def create_backup_folder():
    """Create a backup folder for unnecessary files"""
    backup_folder = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    if not os.path.exists(backup_folder):
        os.makedirs(backup_folder)
    return backup_folder

def get_unnecessary_files():
    """Return list of files that can be removed after merging"""
    return [
        "enhanced_bot.py",
        "additional_commands.py", 
        "command_fixes.py",
        "complete_commands_fix.py",
        "missing_commands_fix.py",
        "leaderboard_achievement_fix.py",
        "timezone_fix.py"
    ]

def main():
    print("🧹 GetAlife Bot Cleanup and Merge Tool")
    print("=" * 50)
    
    # Create backup folder
    backup_folder = create_backup_folder()
    print(f"📁 Created backup folder: {backup_folder}")
    
    # List of files to move to backup
    unnecessary_files = get_unnecessary_files()
    
    moved_files = []
    kept_files = []
    
    for file in unnecessary_files:
        if os.path.exists(file):
            try:
                # Move to backup folder instead of deleting
                shutil.move(file, os.path.join(backup_folder, file))
                moved_files.append(file)
                print(f"📦 Moved {file} to backup")
            except Exception as e:
                print(f"❌ Error moving {file}: {e}")
                kept_files.append(file)
        else:
            print(f"⚠️  {file} not found")
    
    print("\n📊 Summary:")
    print(f"✅ Files moved to backup: {len(moved_files)}")
    print(f"⚠️  Files that couldn't be moved: {len(kept_files)}")
    
    if moved_files:
        print("\n📦 Moved files:")
        for file in moved_files:
            print(f"  - {file}")
    
    if kept_files:
        print("\n⚠️  Files that couldn't be moved:")
        for file in kept_files:
            print(f"  - {file}")
    
    print("\n🎉 Cleanup completed!")
    print("🚀 Your main bot.py now contains all the merged functionality")
    print("📋 Key features integrated:")
    print("  - NFT info command (/nft_info)")
    print("  - Stock split admin command (/stock_split)") 
    print("  - AI portfolio advisor (/advisor)")
    print("  - Achievement system (check_and_award_achievements function)")
    print("  - Achievement list command (/achievement_list)")
    print("  - Achievement checking (/check_achievements)")
    print("  - Gem system (/gem_balance, /claim_daily_gems)")
    print("  - Enhanced achievement tracking")
    print("  - Prefix command compatibility")
    print("  - Automatic achievement rewards")
    
    print(f"\n💾 Backup available in: {backup_folder}")
    print("💡 You can restore any file from the backup if needed")

if __name__ == "__main__":
    main()
