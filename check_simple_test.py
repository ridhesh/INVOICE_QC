import json

print("Checking simple_test.json...")
with open('simple_test.json', 'r') as f:
    data = json.load(f)

print(f"Contains {len(data)} invoice(s)")
print("\nInvoice data:")
print(json.dumps(data, indent=2))

print("\n" + "="*60)
print("Testing with Pydantic schema...")

try:
    from invoice_qc.schemas import Invoice
    
    for i, invoice_data in enumerate(data):
        print(f"\nInvoice {i+1}:")
        try:
            invoice = Invoice(**invoice_data)
            print(f"  [OK] Valid: {invoice.invoice_number}")
            print(f"  Gross total: ${invoice.gross_total}")
            print(f"  Net total: {invoice.net_total}")
            print(f"  Tax amount: {invoice.tax_amount}")
        except Exception as e:
            print(f"  [ERROR] {e}")
except ImportError:
    print("Could not import Invoice schema")