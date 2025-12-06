"""
Check what error is in the fix_test_report.json
"""
import json

print("Checking fix_test_report.json for errors...")
with open('fix_test_report.json', 'r') as f:
    report = json.load(f)

print("\nFull report:")
print(json.dumps(report, indent=2))

print("\n" + "="*60)
print("Error details:")

for result in report.get('results', []):
    print(f"\nInvoice ID: {result.get('invoice_id')}")
    print(f"Valid: {result.get('is_valid')}")
    
    if result.get('errors'):
        print("Errors:")
        for error in result.get('errors', []):
            print(f"  - {error}")