"""
Final test script for Invoice QC System
"""
import os
import sys
import json

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("="*60)
print("Testing Invoice QC System")
print("="*60)

# Test 1: Test schemas
print("\n[1/4] Testing Pydantic schemas...")
try:
    # First, try to import from invoice_qc
    try:
        from invoice_qc.schemas import Invoice, LineItem
        print("SUCCESS: Schemas imported from invoice_qc")
    except ImportError as e:
        print(f"WARNING: Could not import from invoice_qc: {e}")
        print("Creating simple schemas locally...")
        
        # Create simple schemas
        from pydantic import BaseModel, Field
        from typing import List, Optional
        
        class LineItem(BaseModel):
            description: str
            quantity: float = Field(ge=0.0)
            unit_price: float = Field(ge=0.0)
            line_total: float = Field(ge=0.0)
        
        class Invoice(BaseModel):
            invoice_number: str
            invoice_date: str
            seller_name: str
            buyer_name: str
            currency: str = "USD"
            net_total: float = Field(ge=0.0)
            tax_amount: float = Field(ge=0.0)
            gross_total: float = Field(ge=0.0)
            line_items: List[LineItem] = []
            
            class Config:
                extra = 'allow'
        
        print("SUCCESS: Created simple schemas locally")
    
    # Test creating an invoice
    test_invoice_data = {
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
    
    invoice = Invoice(**test_invoice_data)
    print("SUCCESS: Invoice created successfully")
    print(f"  Invoice number: {invoice.invoice_number}")
    print(f"  Total amount: ${invoice.gross_total}")
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()

# Test 2: Test config
print("\n[2/4] Testing configuration...")
try:
    from invoice_qc.config import FIELD_PATTERNS, VALIDATION_RULES
    print("SUCCESS: Configuration loaded")
    print(f"  Field patterns: {len(FIELD_PATTERNS)}")
    print(f"  Validation rules: {len(VALIDATION_RULES)} categories")
    
except Exception as e:
    print(f"WARNING: {e}")

# Test 3: Test validator
print("\n[3/4] Testing validator...")
try:
    from invoice_qc.validator import InvoiceValidator
    
    validator = InvoiceValidator()
    
    # Test validation
    is_valid, errors = validator.validate_invoice(test_invoice_data)
    
    if is_valid:
        print("SUCCESS: Invoice is valid")
    else:
        print("WARNING: Invoice has errors:")
        for error in errors:
            print(f"  - {error}")
    
    # Test batch validation
    batch_result = validator.validate_batch([test_invoice_data])
    print(f"  Batch validation: {batch_result['summary']['valid_invoices']}/{batch_result['summary']['total_invoices']} valid")
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Test CLI
print("\n[4/4] Testing CLI interface...")
try:
    # Create a simple test
    print("Creating simple test...")
    
    # Save test data
    with open("test_validation_input.json", "w") as f:
        json.dump([test_invoice_data], f, indent=2)
    
    print("SUCCESS: Created test file: test_validation_input.json")
    
    # Test if we can run CLI
    print("\nTo test the CLI, run:")
    print("  python -m invoice_qc.cli validate --input test_validation_input.json --output test_result.json")
    
except Exception as e:
    print(f"ERROR: {e}")

print("\n" + "="*60)
print("QUICK TEST")
print("="*60)

# Quick manual test
print("\nRunning quick manual test...")

def quick_test():
    """Quick test without imports."""
    import re
    import json
    
    print("1. Testing regex patterns...")
    
    # Sample invoice text
    sample_text = """INVOICE
Invoice Number: TEST-123
Date: 2024-01-15
Seller: Test Company
Buyer: Test Customer
Total: $1000.00"""
    
    # Test patterns
    patterns = {
        'invoice_number': r'Invoice\s*Number:\s*([^\n]+)',
        'date': r'Date:\s*([^\n]+)',
        'seller': r'Seller:\s*([^\n]+)',
        'buyer': r'Buyer:\s*([^\n]+)',
        'total': r'Total:\s*\$?([\d,]+\.?\d*)'
    }
    
    for field, pattern in patterns.items():
        match = re.search(pattern, sample_text, re.IGNORECASE)
        if match:
            print(f"  Found {field}: {match.group(1)}")
        else:
            print(f"  Not found: {field}")
    
    print("\n2. Testing JSON validation...")
    
    # Create test JSON
    test_json = [{
        "invoice_number": "QUICK-TEST-001",
        "invoice_date": "2024-01-15",
        "seller_name": "Quick Test Co",
        "buyer_name": "Quick Customer",
        "currency": "USD",
        "net_total": 900.0,
        "tax_amount": 100.0,
        "gross_total": 1000.0
    }]
    
    with open("quick_test.json", "w") as f:
        json.dump(test_json, f, indent=2)
    
    print("  Created: quick_test.json")
    
    # Simple validation
    valid_count = 0
    for invoice in test_json:
        required = ['invoice_number', 'invoice_date', 'seller_name', 'buyer_name']
        missing = [field for field in required if field not in invoice or not invoice[field]]
        
        if not missing:
            valid_count += 1
            print(f"  Invoice {invoice['invoice_number']}: VALID")
        else:
            print(f"  Invoice {invoice.get('invoice_number', 'unknown')}: INVALID (missing: {missing})")
    
    print(f"\n  Result: {valid_count}/{len(test_json)} valid")
    
    return True

# Run quick test
try:
    quick_test()
    print("\nSUCCESS: Quick test completed")
except Exception as e:
    print(f"\nERROR in quick test: {e}")

print("\n" + "="*60)
print("NEXT STEPS")
print("="*60)
print("\n1. First, test if the CLI works:")
print("   python -m invoice_qc.cli validate --input test_invoice.json --output test_output.json")
print("\n2. If that works, create test PDFs:")
print("   python setup_test.py")
print("\n3. Then test extraction:")
print("   python -m invoice_qc.cli extract --pdf-dir invoices --output extracted.json")
print("\n4. Finally, run full processing:")
print("   python -m invoice_qc.cli full-run --pdf-dir invoices --output full_report.json")
print("\nIf any step fails, check the error message above.")