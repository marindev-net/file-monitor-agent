#!/usr/bin/env python3
"""
Demo script to test the File Monitor Agent
This simulates files being created and shows how the monitor would process them.
"""

import os
import time
import tempfile
import shutil
from pathlib import Path

def create_demo_files(directory):
    """Create sample files to demonstrate the monitor's behavior."""
    
    files = [
        ("file_starts_with_x.txt", "X - This is a priority message that should trigger an email"),
        ("normal_file.txt", "This is a regular file that doesn't start with X"),
        ("another_x_file.txt", "X marks the spot! This should also trigger an email."),
        ("empty_file.txt", ""),
        ("data_file.txt", "Some data that doesn't start with X\nMultiple lines\nNo email needed"),
    ]
    
    print("Creating demo files in:", directory)
    print("=" * 60)
    
    for filename, content in files:
        filepath = os.path.join(directory, filename)
        with open(filepath, 'w') as f:
            f.write(content)
        
        # Show what would happen
        print(f"\nFile: {filename}")
        print(f"Content: {repr(content[:50] + '...' if len(content) > 50 else content)}")
        
        if content == "":
            print("Action: ⊘ Empty file - No email sent, will be deleted")
        elif content.startswith('X'):
            print("Action: ✉️  Starts with 'X' - Email WILL be sent to jc@b1it.com")
        else:
            print("Action: ⊘ Does not start with 'X' - No email sent, will be deleted")
    
    print("\n" + "=" * 60)

def main():
    print("\n" + "=" * 60)
    print("FILE MONITOR AGENT - DEMONSTRATION")
    print("=" * 60)
    
    # Create a temporary directory for demo
    demo_dir = tempfile.mkdtemp(prefix="file_monitor_demo_")
    
    print(f"\nDemo directory: {demo_dir}")
    print("\nThis demonstrates how the File Monitor Agent would process files.")
    print("Note: No actual emails will be sent in this demo.\n")
    
    input("Press Enter to create demo files...")
    
    create_demo_files(demo_dir)
    
    print("\n" + "=" * 60)
    print("SUMMARY OF ACTIONS")
    print("=" * 60)
    print("\nIf the File Monitor Agent were running:")
    print("1. It would detect these 5 new files")
    print("2. It would send 2 emails (for files starting with 'X')")
    print("3. It would delete all 5 files after processing")
    print("4. It would log all actions to file_monitor.log")
    print("5. It would track processed files to avoid reprocessing")
    
    print("\n" + "=" * 60)
    print("TO RUN THE ACTUAL MONITOR")
    print("=" * 60)
    print("\n1. Edit settings.json with your Gmail credentials")
    print("2. Run: python3 file_monitor.py")
    print("3. Create files in the monitored directory")
    print("4. Watch the log output for processing results")
    
    # Cleanup
    print("\n" + "=" * 60)
    input("Press Enter to clean up demo files...")
    shutil.rmtree(demo_dir)
    print(f"Demo directory deleted: {demo_dir}")
    print("=" * 60)

if __name__ == "__main__":
    main()
