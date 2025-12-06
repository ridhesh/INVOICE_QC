"""
Final check before submission.
"""
import os
import json

print("="*60)
print("FINAL CHECK - Invoice QC System")
print("="*60)

print("\n1. Checking all required files...")
files = [
    'invoice_qc/__init__.py',
    'invoice_qc/schemas.py',
    'invoice_qc/validator.py',
    'invoice_qc/extractor.py',
    'invoice_qc/config.py',
    'invoice_qc/cli.py',
    'simple_api.py',
    'simple_cli.py',
    'minimal_validator.py',
    'requirements.txt',
    'test_invoice.json'
]

all_files_ok = True
for file in files:
    if os.path.exists(file):
        print(f"  ✅ {file}")
    else:
        print(f"  ❌ {file} (MISSING)")
        all_files_ok = False

print("\n2. Testing schema import...")
try:
    from invoice_qc.schemas import Invoice
    print("  ✅ Can import Invoice schema")
    
    # Test creation
    test_data = {
        'invoice_number': 'FINAL-TEST-001',
        'invoice_date': '2024-01-15',
        'seller_name': 'Final Test',
        'buyer_name': 'Final Customer',
        'gross_total': 1000.0
    }
    
    invoice = Invoice(**test_data)
    print(f"  ✅ Created invoice: {invoice.invoice_number}")
    
except Exception as e:
    print(f"  ❌ Schema error: {e}")
    all_files_ok = False

print("\n3. Testing validator...")
try:
    from minimal_validator import MinimalInvoiceValidator
    validator = MinimalInvoiceValidator()
    
    test_data = [{
        'invoice_number': 'VALIDATOR-TEST-001',
        'invoice_date': '2024-01-15',
        'seller_name': 'Validator Test',
        'buyer_name': 'Validator Customer',
        'gross_total': 500.0
    }]
    
    result = validator.validate_batch(test_data)
    print(f"  ✅ Validator works: {result['summary']['valid_invoices']} valid")
    
except Exception as e:
    print(f"  ❌ Validator error: {e}")
    all_files_ok = False

print("\n4. Checking test data files...")
test_files = ['test_invoice.json', 'test_data.json', 'quick_test.json']
for file in test_files:
    if os.path.exists(file):
        try:
            with open(file, 'r') as f:
                data = json.load(f)
            if isinstance(data, list):
                print(f"  ✅ {file}: {len(data)} invoice(s)")
            else:
                print(f"  ✅ {file}: Valid JSON")
        except:
            print(f"  ❌ {file}: Invalid JSON")
    else:
        print(f"  ❌ {file}: Missing")

print("\n" + "="*60)
print("FINAL STATUS:")
print("="*60)

if all_files_ok:
    print("🎉 ALL SYSTEMS GO! READY FOR SUBMISSION!")
    print("\nNext steps:")
    print("1. Fix the extraction display issue (✓ symbol)")
    print("2. Update README.md with documentation")
    print("3. Record your 10-20 minute video")
    print("4. Create GitHub repository")
    print("5. Submit!")
else:
    print("⚠️  Some issues found. Please fix above.")

print("\nTo fix extraction display issue:")
print("Search for '✓' in invoice_qc/extractor.py and invoice_qc/cli.py")
print("Replace with '[OK]'")
print("="*60)