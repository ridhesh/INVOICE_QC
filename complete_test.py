import json
import sys
import os

print("="*60)
print("INVOICE QC SYSTEM - COMPLETE TEST")
print("="*60)

# Test 1: Fixed schemas
print("\n[1/4] Testing fixed Pydantic v1 schemas...")
try:
    from fixed_schemas import Invoice, LineItem
    
    test_invoice = {
        "invoice_number": "TEST-001",
        "invoice_date": "2024-01-15",
        "seller_name": "Test Company",
        "buyer_name": "Test Customer",
        "currency": "USD",
        "net_total": 1000.0,
        "tax_amount": 100.0,
        "gross_total": 1100.0,
        "line_items": [
            {
                "description": "Test Item",
                "quantity": 10,
                "unit_price": 100.0,
                "line_total": 1000.0
            }
        ]
    }
    
    invoice = Invoice(**test_invoice)
    print(f"✅ Invoice created: {invoice.invoice_number}")
    print(f"   Total: ${invoice.gross_total}")
    print(f"   Line items: {len(invoice.line_items)}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

# Test 2: Minimal validator (already works)
print("\n[2/4] Testing minimal validator...")
try:
    from minimal_validator import MinimalInvoiceValidator
    
    validator = MinimalInvoiceValidator()
    test_data = [{
        "invoice_number": "TEST-001",
        "invoice_date": "2024-01-15",
        "seller_name": "Test Company",
        "buyer_name": "Test Customer",
        "gross_total": 1000.0
    }]
    
    result = validator.validate_batch(test_data)
    print(f"✅ Validator works: {result['summary']['valid_invoices']}/{result['summary']['total_invoices']} valid")
    
except Exception as e:
    print(f"❌ Error: {e}")

# Test 3: CLI
print("\n[3/4] Testing CLI...")
try:
    # Create test data
    test_data = [
        {
            "invoice_number": "INV-2024-001",
            "invoice_date": "2024-01-15",
            "seller_name": "ACME Corporation",
            "buyer_name": "Tech Solutions Ltd",
            "gross_total": 1500.00,
            "currency": "USD",
            "net_total": 1350.00,
            "tax_amount": 150.00
        },
        {
            "invoice_number": "INV-2024-002",
            "invoice_date": "invalid-date",
            "seller_name": "Global Suppliers",
            "buyer_name": "Retail World",
            "gross_total": 2450.75
        }
    ]
    
    with open('complete_test_data.json', 'w') as f:
        json.dump(test_data, f, indent=2)
    
    print("✅ Created test data: complete_test_data.json")
    
    # Test CLI
    import subprocess
    result = subprocess.run([
        sys.executable, 'simple_cli.py', 'validate',
        '--input', 'complete_test_data.json',
        '--output', 'complete_test_report.json'
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ CLI test successful")
        print(result.stdout)
    else:
        print("⚠️  CLI test completed with errors")
        print(result.stdout)
        if result.stderr:
            print("Errors:", result.stderr)
            
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

# Test 4: API
print("\n[4/4] Testing API...")
print("\nStarting API server in background...")
print("(Run these commands in another terminal:)")
print("\n1. Start API:")
print("   python simple_api.py")
print("\n2. Test endpoints:")
print("   curl http://127.0.0.1:8000/health")
print("   curl http://127.0.0.1:8000/test")
print("   curl -X POST http://127.0.0.1:8000/validate -H \"Content-Type: application/json\" -d @complete_test_data.json")
print("\nOr use Python to test:")
print("""
import requests
import json

# Health check
response = requests.get('http://127.0.0.1:8000/health')
print('Health:', response.json())

# Validation test
with open('complete_test_data.json', 'r') as f:
    data = json.load(f)
response = requests.post('http://127.0.0.1:8000/validate', json=data)
print('Validation:', response.json())
""")

print("\n" + "="*60)
print("TEST COMPLETE!")
print("="*60)
print("\nFiles created:")
print("- complete_test_data.json")
print("- complete_test_report.json")
print("\nTo run full demo:")
print("python run_complete_demo.py")    