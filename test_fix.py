"""
Test the schema fix.
"""
import json

print("="*60)
print("TESTING SCHEMA FIX")
print("="*60)

# Test data that matches extracted data
test_data = {
    "invoice_number": "TEST-EXTRACTED-001",
    "invoice_date": "2024-01-15",
    "seller_name": "Extracted Company",
    "buyer_name": "Extracted Customer",
    "gross_total": 1234.56,
    "source_file": "test.pdf",
    "extraction_confidence": 0.73
}

print("\nTest data (simulating extracted data):")
print(json.dumps(test_data, indent=2))

print("\n" + "-"*60)
print("Testing with updated schema...")

# Import the updated schema
try:
    # First try to import from invoice_qc
    from invoice_qc.schemas import Invoice
    print("[OK] Imported from invoice_qc.schemas")
except ImportError:
    # Use local version
    print("[WARNING] Could not import from invoice_qc, using local schema...")
    
    from pydantic import BaseModel, Field, validator
    from typing import List, Optional
    from datetime import datetime
    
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
        gross_total: float = Field(ge=0.0)
        currency: str = "USD"
        net_total: Optional[float] = Field(default=None, ge=0.0)
        tax_amount: Optional[float] = Field(default=None, ge=0.0)
        line_items: List[LineItem] = []
        
        class Config:
            extra = 'allow'

try:
    invoice = Invoice(**test_data)
    print("[OK] Schema validation successful!")
    print(f"\nValidated invoice:")
    print(f"  Number: {invoice.invoice_number}")
    print(f"  Date: {invoice.invoice_date}")
    print(f"  Seller: {invoice.seller_name}")
    print(f"  Buyer: {invoice.buyer_name}")
    print(f"  Total: ${invoice.gross_total}")
    print(f"  Net Total: {invoice.net_total}")
    print(f"  Tax Amount: {invoice.tax_amount}")
    print(f"  Currency: {invoice.currency}")
    
except Exception as e:
    print(f"[ERROR] Validation failed: {e}")

print("\n" + "-"*60)
print("Testing validation of extracted.json...")

# Load extracted data
try:
    with open('extracted.json', 'r') as f:
        extracted_data = json.load(f)
    
    print(f"\nLoaded {len(extracted_data)} invoices from extracted.json")
    
    valid_count = 0
    for i, inv in enumerate(extracted_data):
        try:
            invoice = Invoice(**inv)
            valid_count += 1
            print(f"  Invoice {i+1}: [OK] {invoice.invoice_number}")
        except Exception as e:
            print(f"  Invoice {i+1}: [ERROR] {inv.get('invoice_number', 'unknown')} - {str(e)[:50]}...")
    
    print(f"\nSummary: {valid_count}/{len(extracted_data)} valid")
    
except Exception as e:
    print(f"[ERROR] Could not test extracted.json: {e}")

print("\n" + "="*60)
print("NEXT STEPS:")
print("="*60)
print("1. Run: python -m invoice_qc.cli validate --input extracted.json --report validation.json")
print("2. Run: python -m invoice_qc.cli full-run --pdf-dir invoices --report full_report.json")
print("3. Start API: python simple_api.py")