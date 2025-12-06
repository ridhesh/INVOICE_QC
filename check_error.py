import json

print("Checking test_after_fix.json for errors...")
with open('test_after_fix.json', 'r') as f:
    report = json.load(f)

print("\nReport summary:")
summary = report.get('summary', {})
print(f"Total invoices: {summary.get('total_invoices', 0)}")
print(f"Valid: {summary.get('valid_invoices', 0)}")
print(f"Invalid: {summary.get('invalid_invoices', 0)}")

print("\nDetailed results:")
for result in report.get('results', []):
    print(f"\nInvoice: {result.get('invoice_id')}")
    print(f"Valid: {result.get('is_valid')}")
    if result.get('errors'):
        print("Errors:")
        for error in result.get('errors', []):
            print(f"  - {error[:100]}...")  # Show first 100 chars