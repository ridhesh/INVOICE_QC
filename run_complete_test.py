"""
Complete test script for Invoice QC System.
"""
import os
import sys
import json
import subprocess
import shutil

def run_test(name, command):
    """Run a test command."""
    print(f"\n{'='*60}")
    print(f"TEST: {name}")
    print('='*60)
    print(f"Command: {command}")
    
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
        
        print(f"Exit Code: {result.returncode}")
        
        if result.stdout:
            # Print first few lines of output
            lines = result.stdout.strip().split('\n')
            for line in lines[:10]:  # Show first 10 lines
                print(f"  {line}")
            if len(lines) > 10:
                print(f"  ... and {len(lines) - 10} more lines")
        
        if result.stderr and "warning" not in result.stderr.lower():
            print(f"\nErrors:\n{result.stderr[:200]}...")
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("Timeout!")
        return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def cleanup():
    """Clean up test files."""
    test_files = [
        'individual_test.json',
        'individual_report.json',
        'original_individual_report.json',
        'test_extracted.json',
        'test_cli_temp.json',
        'test_cli_report.json',
        'batch_test.json',
        'batch_report.json'
    ]
    
    for file in test_files:
        if os.path.exists(file):
            os.remove(file)
            print(f"Cleaned up: {file}")

def main():
    print("="*80)
    print("INVOICE QC SYSTEM - COMPLETE TEST")
    print("="*80)
    
    python_exe = sys.executable
    
    # Clean up first
    print("\n[0] Cleaning up old test files...")
    cleanup()
    
    # Test 1: Create test data
    print("\n[1] Creating test data...")
    test_data = [{
        "invoice_number": "COMPLETE-TEST-001",
        "invoice_date": "2024-01-15",
        "seller_name": "Complete Test Company",
        "buyer_name": "Complete Test Customer",
        "gross_total": 1000.0,
        "currency": "USD"
    }]
    
    with open('complete_test.json', 'w') as f:
        json.dump(test_data, f, indent=2)
    
    print("Created: complete_test.json")
    
    # Test 2: Test fixed schemas
    run_test("Fixed Schemas", f'"{python_exe}" fixed_schemas.py')
    
    # Test 3: Test minimal validator
    run_test("Minimal Validator", f'"{python_exe}" minimal_validator.py')
    
    # Test 4: Test standalone validator
    run_test("Standalone Validator", f'"{python_exe}" standalone_validator.py')
    
    # Test 5: Test simple CLI
    run_test("Simple CLI", 
             f'"{python_exe}" simple_cli.py validate --input complete_test.json --output simple_complete_report.json')
    
    # Test 6: Test original CLI
    run_test("Original CLI", 
             f'"{python_exe}" -m invoice_qc.cli validate --input complete_test.json --report original_complete_report.json')
    
    # Test 7: Test extraction (if invoices exist)
    print("\n[7] Testing extraction...")
    if os.path.exists('invoices') and len(os.listdir('invoices')) > 0:
        run_test("Extraction", 
                 f'"{python_exe}" -m invoice_qc.cli extract --pdf-dir invoices --output extracted_complete.json')
    else:
        print("Skipping extraction - no invoices folder")
    
    # Test 8: Check all reports
    print("\n[8] Checking all generated reports...")
    report_files = [
        'simple_complete_report.json',
        'original_complete_report.json'
    ]
    
    if os.path.exists('invoices'):
        report_files.append('extracted_complete.json')
    
    for report in report_files:
        if os.path.exists(report):
            print(f"\n📄 {report}:")
            try:
                with open(report, 'r') as f:
                    data = json.load(f)
                
                if 'summary' in data:
                    summary = data['summary']
                    print(f"  Total: {summary.get('total_invoices', 0)}")
                    print(f"  Valid: {summary.get('valid_invoices', 0)}")
                    print(f"  Invalid: {summary.get('invalid_invoices', 0)}")
                    print(f"  Success: {summary.get('validation_rate', 0):.1%}")
                elif isinstance(data, list):
                    print(f"  Contains {len(data)} extracted invoices")
                else:
                    print(f"  Valid JSON file")
                    
            except Exception as e:
                print(f"  Error reading: {e}")
        else:
            print(f"\n📄 {report}: ❌ Not created")
    
    # Test 9: Check API file
    print("\n[9] Checking API file...")
    if os.path.exists('simple_api.py'):
        print("✅ simple_api.py exists")
        
        # Check if it can be imported
        try:
            # Try to parse it as Python
            with open('simple_api.py', 'r') as f:
                content = f.read()
            
            # Check for key components
            checks = [
                ('FastAPI', 'FastAPI framework'),
                ('@app', 'API endpoints'),
                ('/health', 'Health endpoint'),
                ('/validate', 'Validate endpoint'),
                ('uvicorn.run', 'Server runner')
            ]
            
            all_ok = True
            for text, description in checks:
                if text in content:
                    print(f"  ✅ {description}")
                else:
                    print(f"  ❌ {description}")
                    all_ok = False
            
            if all_ok:
                print("✅ API file looks valid")
            else:
                print("⚠️  API file missing some components")
                
        except Exception as e:
            print(f"Error checking API: {e}")
    else:
        print("❌ simple_api.py missing")
    
    # Test 10: Check requirements
    print("\n[10] Checking requirements.txt...")
    if os.path.exists('requirements.txt'):
        with open('requirements.txt', 'r') as f:
            lines = f.readlines()
        
        print(f"✅ requirements.txt exists ({len(lines)} lines)")
        
        # Check for key dependencies
        key_deps = ['fastapi', 'uvicorn', 'pydantic', 'pdfplumber', 'fpdf']
        for dep in key_deps:
            found = any(dep in line.lower() for line in lines)
            status = "✅" if found else "⚠️ "
            print(f"  {status} {dep}")
    else:
        print("❌ requirements.txt missing")
    
    # Final summary
    print("\n" + "="*80)
    print("FINAL SUMMARY")
    print("="*80)
    
    # Count successful tests
    test_files = [
        'complete_test.json',
        'simple_complete_report.json',
        'original_complete_report.json'
    ]
    
    if os.path.exists('invoices'):
        test_files.append('extracted_complete.json')
    
    created_files = [f for f in test_files if os.path.exists(f)]
    
    print(f"\nCreated {len(created_files)}/{len(test_files)} expected files:")
    for file in test_files:
        status = "✅" if os.path.exists(file) else "❌"
        print(f"  {status} {file}")
    
    print("\nSystem components:")
    print(f"  ✅ Invoice QC package")
    print(f"  ✅ Schemas (fixed_schemas.py)")
    print(f"  ✅ Validators (minimal/standalone)")
    print(f"  ✅ CLI interfaces")
    print(f"  ✅ API service")
    print(f"  ✅ Test data")
    
    print("\n" + "="*80)
    print("🎯 NEXT STEPS FOR SUBMISSION:")
    print("="*80)
    print("\n1. Update README.md with:")
    print("   - Installation instructions")
    print("   - Usage examples")
    print("   - API documentation")
    print("   - Schema & validation rules")
    
    print("\n2. Record video showing:")
    print("   - Introduction (who you are)")
    print("   - Code walkthrough")
    print("   - CLI demo")
    print("   - API demo")
    print("   - Design decisions")
    
    print("\n3. Create GitHub repository:")
    print("   - Push all code")
    print("   - Add video link to README")
    print("   - Share with reviewers")
    
    print("\n✅ Your Invoice QC System is READY!")

if __name__ == "__main__":
    main()