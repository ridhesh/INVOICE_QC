"""
Fresh test with clean imports.
"""
import sys
import os

# Force clean imports
if 'invoice_qc' in sys.modules:
    del sys.modules['invoice_qc']
if 'invoice_qc.validator' in sys.modules:
    del sys.modules['invoice_qc.validator']

# Now import fresh
from invoice_qc.validator import InvoiceValidator

print("Fresh import of InvoiceValidator")
print("Testing with minimal invoice...")

test_data = {
    "invoice_number": "FRESH-TEST-001",
    "invoice_date": "2024-01-15",
    "seller_name": "Fresh Test",
    "buyer_name": "Fresh Customer",
    "gross_total": 1000.0
}

validator = InvoiceValidator()
is_valid, errors = validator.validate_invoice(test_data)

if is_valid:
    print("[SUCCESS] Invoice is valid!")
else:
    print("[FAILED] Invoice has errors:")
    for error in errors:
        print(f"  - {error}")

# Test with CLI simulation
print("\n" + "="*60)
print("Simulating CLI validation...")

batch_result = validator.validate_batch([test_data])
print(f"Batch result: {batch_result['summary']['valid_invoices']}/{batch_result['summary']['total_invoices']} valid")