"""
Debug where the error is coming from.
"""
import traceback
import sys

# Monkey-patch to catch the error
original_validate_invoice = None

def debug_validate_invoice(self, invoice_data):
    """Wrapped version to catch errors."""
    try:
        return original_validate_invoice(self, invoice_data)
    except Exception as e:
        print("="*60)
        print("ERROR CAUGHT in validate_invoice!")
        print(f"Error: {e}")
        print("\nTraceback:")
        traceback.print_exc()
        print("="*60)
        
        # Re-raise so CLI can handle it
        raise

# Apply the patch
import invoice_qc.validator
original_validate_invoice = invoice_qc.validator.InvoiceValidator.validate_invoice
invoice_qc.validator.InvoiceValidator.validate_invoice = debug_validate_invoice

# Now run the test
from invoice_qc.validator import InvoiceValidator

test_data = {
    "invoice_number": "DEBUG-TEST-001",
    "invoice_date": "2024-01-15",
    "seller_name": "Debug Test",
    "buyer_name": "Debug Customer",
    "gross_total": 1000.0
}

print("Testing with debug wrapper...")
validator = InvoiceValidator()

try:
    is_valid, errors = validator.validate_invoice(test_data)
    print(f"\nResult: is_valid={is_valid}, errors={errors}")
except Exception as e:
    print(f"\nException caught: {e}")