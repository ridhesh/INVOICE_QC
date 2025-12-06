"""
Check the validation reports to see what errors are happening.
"""
import json
import os

print("="*60)
print("CHECKING VALIDATION REPORTS")
print("="*60)

# Check original_cli_report.json
if os.path.exists('original_cli_report.json'):
    print("\n[1] original_cli_report.json contents:")
    print("-"*40)
    with open('original_cli_report.json', 'r') as f:
        report = json.load(f)
    
    summary = report.get('summary', {})
    print(f"Total invoices: {summary.get('total_invoices', 0)}")
    print(f"Valid: {summary.get('valid_invoices', 0)}")
    print(f"Invalid: {summary.get('invalid_invoices', 0)}")
    
    if 'results' in report and report['results']:
        print("\nDetailed errors:")
        for result in report['results']:
            if result.get('errors'):
                for error in result['errors']:
                    print(f"  - {error}")

# Check simple_cli_report.json
if os.path.exists('simple_cli_report.json'):
    print("\n[2] simple_cli_report.json contents:")
    print("-"*40)
    with open('simple_cli_report.json', 'r') as f:
        report = json.load(f)
    
    summary = report.get('summary', {})
    print(f"Total invoices: {summary.get('total_invoices', 0)}")
    print(f"Valid: {summary.get('valid_invoices', 0)}")
    print(f"Invalid: {summary.get('invalid_invoices', 0)}")

# Check extracted.json
if os.path.exists('extracted.json'):
    print("\n[3] extracted.json contents:")
    print("-"*40)
    with open('extracted.json', 'r') as f:
        data = json.load(f)
    
    print(f"Extracted {len(data)} invoices:")
    for i, invoice in enumerate(data):
        print(f"\nInvoice {i+1}:")
        print(f"  Invoice Number: {invoice.get('invoice_number', 'N/A')}")
        print(f"  Seller: {invoice.get('seller_name', 'N/A')}")
        print(f"  Buyer: {invoice.get('buyer_name', 'N/A')}")
        print(f"  Total: {invoice.get('gross_total', 'N/A')}")
        print(f"  Confidence: {invoice.get('extraction_confidence', 'N/A')}")

print("\n" + "="*60)
print("DIAGNOSTIC COMPLETE")
print("="*60)