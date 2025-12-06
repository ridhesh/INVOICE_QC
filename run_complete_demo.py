cat > run_complete_demo.py << 'EOF'
"""
Complete demo of Invoice QC System.
"""
import subprocess
import sys
import os
import time
import json

def run_command(cmd):
    """Run a command and print output."""
    print(f"\n>>> {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)
    return result.returncode

def main():
    print("="*60)
    print("INVOICE QC SYSTEM - COMPLETE DEMO")
    print("="*60)
    
    # Step 1: Test schemas
    print("\n[1/5] Testing fixed Pydantic schemas...")
    run_command(f'"{sys.executable}" fixed_schemas.py')
    
    # Step 2: Create test data
    print("\n[2/5] Creating test data...")
    test_data = [
        {
            "invoice_number": "INV-DEMO-001",
            "invoice_date": "2024-01-15",
            "seller_name": "Demo Corporation",
            "buyer_name": "Demo Customer Inc",
            "currency": "USD",
            "net_total": 1000.00,
            "tax_amount": 100.00,
            "gross_total": 1100.00,
            "line_items": [
                {
                    "description": "Software License",
                    "quantity": 1,
                    "unit_price": 900.00,
                    "line_total": 900.00
                },
                {
                    "description": "Support",
                    "quantity": 2,
                    "unit_price": 100.00,
                    "line_total": 200.00
                }
            ]
        },
        {
            "invoice_number": "INV-DEMO-002",
            "invoice_date": "2024-02-20",
            "seller_name": "Supplier Co",
            "buyer_name": "Client Ltd",
            "gross_total": 2500.00
        },
        {
            "invoice_number": "INV-DEMO-003",
            "seller_name": "Missing Date Corp",
            "buyer_name": "Missing Fields Ltd",
            "gross_total": 500.00
            # Missing invoice_date
        }
    ]
    
    with open('demo_data.json', 'w') as f:
        json.dump(test_data, f, indent=2)
    
    print("✅ Created demo_data.json with 3 test invoices")
    
    # Step 3: Test CLI
    print("\n[3/5] Testing CLI validation...")
    run_command(f'"{sys.executable}" simple_cli.py validate --input demo_data.json --output demo_report.json')
    
    # Step 4: Show report
    print("\n[4/5] Showing validation report...")
    try:
        with open('demo_report.json', 'r') as f:
            report = json.load(f)
        
        summary = report['summary']
        print(f"\n📊 VALIDATION SUMMARY:")
        print(f"   Total invoices: {summary['total_invoices']}")
        print(f"   Valid: {summary['valid_invoices']}")
        print(f"   Invalid: {summary['invalid_invoices']}")
        print(f"   Success rate: {summary['validation_rate']:.1%}")
        
        print(f"\n📋 DETAILED RESULTS:")
        for result in report['results']:
            status = "✅ VALID" if result['is_valid'] else "❌ INVALID"
            print(f"\n   {status} - Invoice: {result['invoice_id']}")
            if result['errors']:
                print(f"     Errors: {', '.join(result['errors'])}")
                
    except Exception as e:
        print(f"❌ Could not read report: {e}")
    
    # Step 5: API instructions
    print("\n[5/5] API Instructions")
    print("="*60)
    print("\nTo run the API:")
    print(f'1. Open a NEW terminal and run: "{sys.executable}" simple_api.py')
    print("\n2. In this terminal, test the API:")
    print("""
   # Test health endpoint
   curl http://127.0.0.1:8000/health
   
   # Test with sample data
   curl http://127.0.0.1:8000/test
   
   # Validate our demo data
   curl -X POST http://127.0.0.1:8000/validate -H "Content-Type: application/json" -d @demo_data.json
   
   Or using Python:
   python -c "
   import requests, json
   with open('demo_data.json', 'r') as f:
       data = json.load(f)
   response = requests.post('http://127.0.0.1:8000/validate', json=data)
   print(json.dumps(response.json(), indent=2))
   "
   """)
    
    print("\n" + "="*60)
    print("DEMO COMPLETE!")
    print("="*60)
    print("\n📁 Files created:")
    print("- demo_data.json (3 test invoices)")
    print("- demo_report.json (validation results)")
    print("\n🎯 System features demonstrated:")
    print("1. Schema validation with Pydantic v1")
    print("2. Business rule validation")
    print("3. CLI interface with reporting")
    print("4. REST API (run separately)")
    print("5. Error handling and reporting")
    
    # Clean up old API if running
    try:
        import requests
        requests.get('http://127.0.0.1:8000/health', timeout=1)
        print("\n⚠️  Note: API might already be running on port 8000")
        print("   Use 'netstat -ano | findstr :8000' to check")
        print("   Or change port in simple_api.py")
    except:
        pass

if __name__ == "__main__":
    main()
EOF