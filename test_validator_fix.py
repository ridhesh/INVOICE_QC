"""
Test the validator fix.
"""
from invoice_qc.validator import InvoiceValidator

print("Testing validator with minimal invoice data...")

# Minimal invoice data (like what's in simple_test.json)
test_data = {
    "invoice_number": "TEST-001",
    "invoice_date": "2024-01-15",
    "seller_name": "Test Company",
    "buyer_name": "Test Customer",
    "gross_total": 1000.0
}

print(f"\nTest data:")
for key, value in test_data.items():
    print(f"  {key}: {value}")

validator = InvoiceValidator()

print("\n" + "="*60)
print("Validating invoice...")

is_valid, errors = validator.validate_invoice(test_data)

if is_valid:
    print("[SUCCESS] Invoice is valid!")
else:
    print("[FAILED] Invoice has errors:")
    for error in errors:
        print(f"  - {error}")

print("\n" + "="*60)
print("Testing batch validation...")

batch_result = validator.validate_batch([test_data])
summary = batch_result['summary']

print(f"Batch validation result:")
print(f"  Total invoices: {summary['total_invoices']}")
print(f"  Valid: {summary['valid_invoices']}")
print(f"  Invalid: {summary['invalid_invoices']}")
print(f"  Success rate: {summary['validation_rate']:.1%}")

if summary['error_counts']:
    print(f"  Errors: {summary['error_counts']}")