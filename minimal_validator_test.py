"""
Minimal test to isolate the validator issue.
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# First, let's test the schema directly
print("="*60)
print("DIRECT SCHEMA TEST")
print("="*60)

test_data = {
    "invoice_number": "DIRECT-TEST-001",
    "invoice_date": "2024-01-15",
    "seller_name": "Direct Test",
    "buyer_name": "Direct Customer",
    "gross_total": 1000.0
}

print(f"\nTest data: {test_data}")

try:
    # Try to import and use schema directly
    from invoice_qc.schemas import Invoice
    
    try:
        invoice = Invoice(**test_data)
        print("\n[SUCCESS] Schema validation passed!")
        print(f"  Invoice: {invoice.invoice_number}")
        print(f"  Gross total: ${invoice.gross_total}")
        print(f"  Net total: {invoice.net_total}")
        print(f"  Tax amount: {invoice.tax_amount}")
    except Exception as e:
        print(f"\n[SCHEMA ERROR] {e}")
        
except ImportError as e:
    print(f"\n[IMPORT ERROR] Could not import schema: {e}")

print("\n" + "="*60)
print("DIRECT VALIDATOR TEST")
print("="*60)

try:
    from invoice_qc.validator import InvoiceValidator
    
    validator = InvoiceValidator()
    
    print("\nTesting single invoice validation...")
    is_valid, errors = validator.validate_invoice(test_data)
    
    if is_valid:
        print("[SUCCESS] Validator says invoice is valid")
    else:
        print("[FAILED] Validator says invoice is invalid:")
        for error in errors:
            print(f"  - {error}")
    
    print("\nTesting batch validation...")
    batch_result = validator.validate_batch([test_data])
    
    print(f"Batch result: {batch_result['summary']['valid_invoices']}/{batch_result['summary']['total_invoices']} valid")
    
except ImportError as e:
    print(f"\n[IMPORT ERROR] Could not import validator: {e}")
except Exception as e:
    print(f"\n[VALIDATOR ERROR] {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*60)
print("WORKAROUND: Create a simpler validator")
print("="*60)

# Create a simple working validator
class SimpleWorkingValidator:
    def validate_invoice(self, invoice_data):
        """Simple validation that always works for minimal invoices."""
        errors = []
        
        # Check required fields
        required = ['invoice_number', 'invoice_date', 'seller_name', 'buyer_name', 'gross_total']
        for field in required:
            if field not in invoice_data or not invoice_data[field]:
                errors.append(f"missing_{field}")
        
        # Check gross_total is positive
        if 'gross_total' in invoice_data and invoice_data['gross_total'] < 0:
            errors.append("negative_gross_total")
        
        return len(errors) == 0, errors
    
    def validate_batch(self, invoices):
        results = []
        valid_count = 0
        
        for idx, inv in enumerate(invoices):
            invoice_id = inv.get('invoice_number', f'invoice_{idx}')
            is_valid, errors = self.validate_invoice(inv)
            
            if is_valid:
                valid_count += 1
            
            results.append({
                "invoice_id": invoice_id,
                "is_valid": is_valid,
                "errors": errors
            })
        
        return {
            "summary": {
                "total_invoices": len(invoices),
                "valid_invoices": valid_count,
                "invalid_invoices": len(invoices) - valid_count,
                "validation_rate": valid_count / len(invoices) if invoices else 0
            },
            "results": results
        }

print("\nTesting with simple working validator...")
simple_validator = SimpleWorkingValidator()
is_valid, errors = simple_validator.validate_invoice(test_data)

if is_valid:
    print("[SUCCESS] Simple validator says invoice is valid")
else:
    print("[FAILED] Simple validator says invoice is invalid:")
    for error in errors:
        print(f"  - {error}")