"""
Test everything in one script.
"""
import os
import sys
import json
import subprocess

def run_command(cmd, description):
    """Run a command and print results."""
    print(f"\n{'='*60}")
    print(f"TEST: {description}")
    print(f"{'='*60}")
    print(f"Command: {cmd}")
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)
        
        print(f"Exit Code: {result.returncode}")
        
        if result.stdout:
            print(f"\nSTDOUT:\n{result.stdout}")
        
        if result.stderr and "warning" not in result.stderr.lower():
            print(f"\nSTDERR:\n{result.stderr}")
        
        return result.returncode == 0
        
    except subprocess.TimeoutExpired:
        print("[ERROR] Command timed out!")
        return False
    except Exception as e:
        print(f"[ERROR] {e}")
        return False

def check_file(filename):
    """Check if file exists and is valid JSON."""
    if os.path.exists(filename):
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            return True, f"[OK] {filename} (valid JSON)"
        except json.JSONDecodeError:
            return False, f"[ERROR] {filename} (invalid JSON)"
    else:
        return False, f"[ERROR] {filename} (missing)"

def main():
    print("Invoice QC System - Complete Test")
    print("="*60)
    
    python_exe = sys.executable
    
    # Clean up first
    print("\n[1/8] Cleaning up...")
    for dir_name in ['__pycache__', 'invoice_qc/__pycache__']:
        if os.path.exists(dir_name):
            import shutil
            shutil.rmtree(dir_name)
    
    if not os.path.exists('invoices'):
        os.makedirs('invoices')
    
    # Test 1: Test schemas
    print("\n[2/8] Testing schemas...")
    run_command(f'"{python_exe}" fixed_schemas.py', "Test Pydantic Schemas")
    
    # Test 2: Test minimal validator
    print("\n[3/8] Testing minimal validator...")
    run_command(f'"{python_exe}" minimal_validator.py', "Test Minimal Validator")
    
    # Test 3: Test standalone validator
    print("\n[4/8] Testing standalone validator...")
    run_command(f'"{python_exe}" standalone_validator.py', "Test Standalone Validator")
    
    # Create test data
    print("\n[5/8] Creating test data...")
    test_data = [{
        "invoice_number": "TEST-001",
        "invoice_date": "2024-01-15",
        "seller_name": "Test Company",
        "buyer_name": "Test Customer",
        "gross_total": 1000.0
    }]
    
    with open('simple_test.json', 'w') as f:
        json.dump(test_data, f, indent=2)
    print("[OK] Created: simple_test.json")
    
    # Test 4: Test simple CLI
    print("\n[6/8] Testing simple CLI...")
    run_command(
        f'"{python_exe}" simple_cli.py validate --input simple_test.json --output simple_cli_report.json',
        "Test Simple CLI"
    )
    
    # Test 5: Test validation with original CLI
    print("\n[7/8] Testing original CLI...")
    run_command(
        f'"{python_exe}" -m invoice_qc.cli validate --input simple_test.json --report original_cli_report.json',
        "Test Original CLI Validation"
    )
    
    # Test 6: Check what files were created
    print("\n[8/8] Checking created files...")
    files_to_check = [
        'simple_test.json',
        'simple_cli_report.json',
        'original_cli_report.json'
    ]
    
    print(f"\n{'='*60}")
    print("FILES CHECK:")
    print('='*60)
    
    all_ok = True
    for file in files_to_check:
        exists, message = check_file(file)
        print(message)
        if not exists:
            all_ok = False
    
    # Try to read and display a report
    report_file = 'simple_cli_report.json'
    if os.path.exists(report_file):
        print(f"\n{'='*60}")
        print(f"REPORT CONTENTS ({report_file}):")
        print('='*60)
        try:
            with open(report_file, 'r') as f:
                report = json.load(f)
                summary = report.get('summary', {})
                print(f"Total invoices: {summary.get('total_invoices', 0)}")
                print(f"Valid: {summary.get('valid_invoices', 0)}")
                print(f"Invalid: {summary.get('invalid_invoices', 0)}")
                print(f"Success rate: {summary.get('validation_rate', 0):.1%}")
        except Exception as e:
            print(f"[ERROR] Could not read report: {e}")
    
    print(f"\n{'='*60}")
    print("TEST SUMMARY:")
    print('='*60)
    if all_ok:
        print("[OK] All tests passed!")
    else:
        print("[WARNING] Some tests failed or files missing")
    
    print(f"\n{'='*60}")
    print("NEXT STEPS:")
    print('='*60)
    print("1. Test extraction: python -m invoice_qc.cli extract --pdf-dir invoices --output extracted.json")
    print("2. Start API: python simple_api.py")
    print("3. Test API in browser: http://127.0.0.1:8000/health")
    print("4. Or test API with curl: curl http://127.0.0.1:8000/test")

if __name__ == "__main__":
    main()