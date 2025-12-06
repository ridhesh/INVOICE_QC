"""
Find the checkmark symbol in files.
"""
import os

print("Searching for ✓ symbol in Python files...")

for root, dirs, files in os.walk('.'):
    for file in files:
        if file.endswith('.py'):
            filepath = os.path.join(root, file)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if '✓' in content:
                    print(f"Found ✓ in: {filepath}")
                    # Show context
                    lines = content.split('\n')
                    for i, line in enumerate(lines):
                        if '✓' in line:
                            print(f"  Line {i+1}: {line.strip()[:50]}...")
            except:
                pass

print("\nTo fix, replace '✓' with '[OK]' in those files.")