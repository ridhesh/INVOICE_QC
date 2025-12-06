"""
Fix the checkmark symbol issue.
"""
import os

def fix_file(filepath):
    """Replace ✓ with [OK] in a file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        if '✓' in content:
            new_content = content.replace('✓', '[OK]')
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True, f"Fixed ✓ in {filepath}"
        else:
            return False, f"No ✓ in {filepath}"
            
    except Exception as e:
        return False, f"Error with {filepath}: {e}"

print("Fixing checkmark symbol issue...")

files_to_check = [
    'invoice_qc/extractor.py',
    'invoice_qc/cli.py'
]

for filepath in files_to_check:
    if os.path.exists(filepath):
        fixed, message = fix_file(filepath)
        if fixed:
            print(f"✅ {message}")
        else:
            print(f"ℹ️  {message}")
    else:
        print(f"❌ {filepath} not found")

print("\nNow test extraction again:")
print("python -m invoice_qc.cli extract --pdf-dir invoices --output test_fixed.json")