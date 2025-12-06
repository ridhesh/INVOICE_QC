"""
Test the validation fix.
"""
import json

print("="*60)
print("TESTING VALIDATION FIX")
print("="*60)

# Test the problematic data from simple_test.json
problematic_data = {
    "invoice_number": "TEST-001",
    "invoice_date": "2024-01-15",
    "seller_name": "Test Company",
    "buyer_name": "Test Customer",
    "gross_total": 1000.0
}

print("\nTest data (from simple_test.json):")
print(json.dumps(problematic_data, indent=2))

print("\n" + "-"*60)
print("Testing with updated schema...")

try:
    # Import the updated schema
    from invoice_qc.schemas import Invoice
    
    try:
        invoice = Invoice(**problematic_data)
        print("[SUCCESS] Invoice validated successfully!")
        print(f"\nValidated invoice:")
        print(f"  Number: {invoice.invoice_number}")
        print(f"  Date: {invoice.invoice_date}")
        print(f"  Seller: {invoice.seller_name}")
        print(f"  Buyer: {invoice.buyer_name}")
        print(f"  Total: ${invoice.gross_total}")
        print(f"  Net Total: {invoice.net_total}")
        print(f"  Tax Amount: {invoice.tax_amount}")
        
    except Exception as e:
        print(f"[FAILED] Validation error: {e}")
        
except ImportError as e:
    print(f"[ERROR] Could not import schema: {e}")

print("\n" + "-"*60)
print("Testing with original CLI...")

# Save test data
with open('test_validation_fix.json', 'w') as f:
    json.dump([problematic_data], f, indent=2)

print("Created test_validation_fix.json")
print("\nNow run: python -m invoice_qc.cli validate --input test_validation_fix.json --report fix_test_report.json")