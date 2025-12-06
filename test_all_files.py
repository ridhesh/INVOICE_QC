"""
Test ALL files in the Invoice QC System.
"""
import os
import sys
import json
import subprocess
import importlib.util

print("="*80)
print("INVOICE QC SYSTEM - COMPLETE FILE TEST")
print("="*80)

def test_file_exists(filename, description=""):
    """Test if a file exists."""
    exists = os.path.exists(filename)
    status = "✅" if exists else "❌"
    desc = f" ({description})" if description else ""
    print(f"{status} {filename}{desc}")
    return exists

def test_python_file(filename):
    """Test if a Python file can be imported/executed."""
    try:
        if filename == "__init__.py":
            return True  # Skip __init__.py
        
        # Try to import the module
        module_name = filename.replace('.py', '').replace('/', '.').replace('\\', '.')
        if module_name.startswith('invoice_qc.'):
            # It's part of the package
            spec = importlib.util.spec_from_file_location(
                module_name, 
                filename if os.path.exists(filename) else filename.replace('.', '/') + '.py'
            )
            if spec:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                print(f"   ✅ Can import: {module_name}")
                return True
        
        # Try to execute it
        result = subprocess.run([sys.executable, filename], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"   ✅ Can execute: {filename}")
            return True
        else:
            print(f"   ❌ Cannot execute: {filename}")
            if result.stderr:
                print(f"      Error: {result.stderr[:100]}...")
            return False
            
    except Exception as e:
        print(f"   ❌ Error testing {filename}: {str(e)[:100]}...")
        return False

def test_json_file(filename):
    """Test if a JSON file is valid."""
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
        print(f"   ✅ Valid JSON with {len(data) if isinstance(data, list) else 1} item(s)")
        return True
    except json.JSONDecodeError as e:
        print(f"   ❌ Invalid JSON: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Error reading {filename}: {e}")
        return False

def test_directory_structure():
    """Test the complete directory structure."""
    print("\n" + "="*80)
    print("DIRECTORY STRUCTURE TEST")
    print("="*80)
    
    expected_structure = {
        "invoice_qc/": [
            "__init__.py",
            "schemas.py",
            "validator.py", 
            "extractor.py",
            "config.py",
            "cli.py"
        ],
        "invoices/": [
            "invoice_simple.pdf",
            "invoice_text.txt",
            "test_simple.pdf"
        ],
        ".": [
            "requirements.txt",
            "README.md",
            "simple_api.py",
            "simple_cli.py",
            "minimal_validator.py",
            "standalone_validator.py",
            "fixed_schemas.py",
            "create_test_pdfs.py",
            "setup_test.py",
            "test_final.py",
            "test_data.json",
            "test_invoice.json",
            "quick_test.json",
            "demo_invoices.json",
            "api_test_data.json"
        ]
    }
    
    all_good = True
    
    for directory, files in expected_structure.items():
        print(f"\n📁 {directory}")
        if directory != "." and not os.path.exists(directory):
            print(f"   ❌ Directory missing: {directory}")
            all_good = False
            continue
            
        for file in files:
            filepath = os.path.join(directory, file) if directory != "." else file
            if test_file_exists(filepath):
                # Test file type
                if file.endswith('.py'):
                    if not test_python_file(filepath):
                        all_good = False
                elif file.endswith('.json'):
                    if not test_json_file(filepath):
                        all_good = False
            else:
                all_good = False
    
    return all_good

def test_core_functionality():
    """Test core system functionality."""
    print("\n" + "="*80)
    print("CORE FUNCTIONALITY TEST")
    print("="*80)
    
    tests = []
    
    # Test 1: Schema validation
    print("\n[1] Testing Pydantic schemas...")
    try:
        result = subprocess.run([sys.executable, "fixed_schemas.py"], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0 and "[OK]" in result.stdout:
            print("   ✅ Schema validation working")
            tests.append(True)
        else:
            print(f"   ❌ Schema test failed: {result.stderr[:100] if result.stderr else 'Unknown error'}")
            tests.append(False)
    except Exception as e:
        print(f"   ❌ Schema test error: {e}")
        tests.append(False)
    
    # Test 2: Minimal validator
    print("\n[2] Testing minimal validator...")
    try:
        result = subprocess.run([sys.executable, "minimal_validator.py"], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0 and "MINIMAL VALIDATOR TEST" in result.stdout:
            print("   ✅ Minimal validator working")
            tests.append(True)
        else:
            print(f"   ❌ Minimal validator failed")
            tests.append(False)
    except Exception as e:
        print(f"   ❌ Minimal validator error: {e}")
        tests.append(False)
    
    # Test 3: Simple CLI
    print("\n[3] Testing simple CLI...")
    try:
        # Create test data
        test_data = [{
            "invoice_number": "CLI-TEST-001",
            "invoice_date": "2024-01-15",
            "seller_name": "CLI Test",
            "buyer_name": "CLI Customer",
            "gross_total": 500.0
        }]
        
        with open('test_cli_temp.json', 'w') as f:
            json.dump(test_data, f)
        
        result = subprocess.run(
            [sys.executable, "simple_cli.py", "validate", 
             "--input", "test_cli_temp.json", 
             "--output", "test_cli_report.json"],
            capture_output=True, text=True, timeout=10
        )
        
        if result.returncode == 0 and "[OK]" in result.stdout:
            print("   ✅ Simple CLI working")
            tests.append(True)
            
            # Check report was created
            if os.path.exists("test_cli_report.json"):
                print("   ✅ CLI report created")
                with open("test_cli_report.json", 'r') as f:
                    report = json.load(f)
                print(f"   📊 Result: {report['summary']['valid_invoices']}/{report['summary']['total_invoices']} valid")
            else:
                print("   ❌ CLI report not created")
                tests.append(False)
        else:
            print(f"   ❌ Simple CLI failed: {result.stderr[:100] if result.stderr else 'Unknown error'}")
            tests.append(False)
            
        # Clean up
        for f in ['test_cli_temp.json', 'test_cli_report.json']:
            if os.path.exists(f):
                os.remove(f)
                
    except Exception as e:
        print(f"   ❌ Simple CLI error: {e}")
        tests.append(False)
    
    # Test 4: Extraction (skip if no invoices folder)
    print("\n[4] Testing extraction...")
    if os.path.exists('invoices') and len(os.listdir('invoices')) > 0:
        try:
            result = subprocess.run(
                [sys.executable, "-m", "invoice_qc.cli", "extract",
                 "--pdf-dir", "invoices",
                 "--output", "test_extracted.json"],
                capture_output=True, text=True, timeout=30
            )
            
            if result.returncode == 0 and "[EXTRACT]" in result.stdout:
                print("   ✅ Extraction working")
                tests.append(True)
                
                if os.path.exists("test_extracted.json"):
                    with open("test_extracted.json", 'r') as f:
                        data = json.load(f)
                    print(f"   📊 Extracted {len(data)} invoices")
                    os.remove("test_extracted.json")
                else:
                    print("   ❌ No extracted file created")
                    tests.append(False)
            else:
                print(f"   ❌ Extraction failed: {result.stderr[:100] if result.stderr else 'Unknown error'}")
                tests.append(False)
                
        except Exception as e:
            print(f"   ❌ Extraction error: {e}")
            tests.append(False)
    else:
        print("   ⚠️  Skipping extraction (no invoices folder)")
        tests.append(True)  # Not a failure
    
    # Test 5: API (test if file exists and looks valid)
    print("\n[5] Testing API file...")
    if os.path.exists("simple_api.py"):
        with open("simple_api.py", 'r') as f:
            content = f.read()
        
        api_checks = [
            ("FastAPI" in content, "FastAPI import"),
            ("@app.get" in content or "@app.post" in content, "API endpoints"),
            ("/health" in content, "Health endpoint"),
            ("/validate" in content, "Validate endpoint")
        ]
        
        all_checks_passed = True
        for check_passed, check_name in api_checks:
            if check_passed:
                print(f"   ✅ {check_name}")
            else:
                print(f"   ❌ {check_name}")
                all_checks_passed = False
        
        tests.append(all_checks_passed)
    else:
        print("   ❌ API file missing")
        tests.append(False)
    
    return all(tests)

def test_data_files():
    """Test all data/JSON files."""
    print("\n" + "="*80)
    print("DATA FILES TEST")
    print("="*80)
    
    data_files = [
        "test_invoice.json",
        "test_data.json", 
        "quick_test.json",
        "demo_invoices.json",
        "api_test_data.json"
    ]
    
    all_valid = True
    for file in data_files:
        if os.path.exists(file):
            print(f"\n📄 {file}:")
            if test_json_file(file):
                with open(file, 'r') as f:
                    data = json.load(f)
                if isinstance(data, list):
                    print(f"   📊 Contains {len(data)} invoice(s)")
                    if len(data) > 0:
                        first = data[0]
                        print(f"   🔍 Sample: {first.get('invoice_number', 'No invoice number')}")
            else:
                all_valid = False
        else:
            print(f"\n📄 {file}: ❌ Missing")
            all_valid = False
    
    return all_valid

def main():
    """Run all tests."""
    print("Testing Invoice QC System...")
    
    # Test 1: Directory structure
    structure_ok = test_directory_structure()
    
    # Test 2: Data files
    data_ok = test_data_files()
    
    # Test 3: Core functionality
    core_ok = test_core_functionality()
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    print(f"\n📁 Directory Structure: {'✅ PASS' if structure_ok else '❌ FAIL'}")
    print(f"📄 Data Files: {'✅ PASS' if data_ok else '❌ FAIL'}")
    print(f"⚙️  Core Functionality: {'✅ PASS' if core_ok else '❌ FAIL'}")
    
    overall = structure_ok and data_ok and core_ok
    
    print("\n" + "="*80)
    if overall:
        print("🎉 ALL TESTS PASSED! SYSTEM IS READY FOR SUBMISSION!")
        print("\nNext steps:")
        print("1. Update README.md with detailed documentation")
        print("2. Record your explanation video")
        print("3. Create GitHub repository and push code")
        print("4. Submit the assignment!")
    else:
        print("⚠️  SOME TESTS FAILED. Please fix the issues above.")
    
    print("="*80)
    
    return overall

if __name__ == "__main__":
    main()