"""
Run all tests for Invoice QC System
"""
import subprocess
import sys
import os

def run_test(name, command):
    """Run a test command and report results."""
    print(f"\n{'='*60}")
    print(f"TEST: {name}")
    print(f"{'='*60}")
    
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    
    print(f"Command: {command}")
    print(f"Exit Code: {result.returncode}")
    
    if result.stdout:
        print(f"\nSTDOUT:\n{result.stdout}")
    
    if result.stderr:
        print(f"\nSTDERR:\n{result.stderr}")
    
    return result.returncode == 0

def main():
    print("Invoice QC System - Complete Test Suite")
    print("="*60)
    
    python_exe = sys.executable
    
    # Test 1: Create test PDFs
    print("\n[1/6] Creating test PDFs...")
    os.system(f'"{python_exe}" create_test_pdfs.py')
    
    # Test 2: Setup test environment
    print("\n[2/6] Setting up test environment...")
    os.system(f'"{python_exe}" setup_test.py')
    
    # Test 3: Test schemas
    print("\n[3/6] Testing schemas...")
    run_test("Pydantic Schemas", f'"{python_exe}" fixed_schemas.py')
    
    # Test 4: Test simple CLI
    print("\n[4/6] Testing simple CLI...")
    run_test("Simple CLI Validation", 
             f'"{python_exe}" simple_cli.py validate --input test_invoice.json --output simple_report.json')
    
    # Test 5: Test full extraction and validation
    print("\n[5/6] Testing full extraction...")
    run_test("PDF Extraction", 
             f'"{python_exe}" -m invoice_qc.cli extract --pdf-dir invoices --output extracted_test.json')
    
    # Test 6: Test validation of extracted data
    print("\n[6/6] Testing validation of extracted data...")
    success = run_test("Validation", 
                      f'"{python_exe}" -m invoice_qc.cli validate --input extracted_test.json --report validation_test.json')
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    # Check if files exist
    files_to_check = [
        'test_invoice.json',
        'extracted_test.json',
        'validation_test.json',
        'simple_report.json'
    ]
    
    print("\nFiles created:")
    for file in files_to_check:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} (missing)")
    
    print("\nNext steps:")
    print("1. Check extracted_test.json to see what was extracted from PDFs")
    print("2. Check validation_test.json for validation errors")
    print("3. Run API: python simple_api.py")
    print("4. Test API: curl http://127.0.0.1:8000/test")

if __name__ == "__main__":
    main()