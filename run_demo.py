"""
Demo script to showcase the Invoice QC System.
"""
import subprocess
import sys
import os

print("="*60)
print("Invoice QC System - DEMO")
print("="*60)

# 1. Setup test environment
print("\n[1/3] Setting up test environment...")
os.system("python setup_test.py")

# 2. Test extraction
print("\n[2/3] Testing PDF extraction...")
result = subprocess.run([
    sys.executable, "-m", "invoice_qc.cli", 
    "extract", 
    "--pdf-dir", "invoices",
    "--output", "extracted_demo.json"
], capture_output=True, text=True)

print(result.stdout)
if result.stderr:
    print("Errors:", result.stderr)

# 3. Test validation (non-strict mode)
print("\n[3/3] Testing validation (non-strict mode)...")
result = subprocess.run([
    sys.executable, "-m", "invoice_qc.cli",
    "validate",
    "--input", "test_invoice.json",
    "--report", "validation_demo.json"
], capture_output=True, text=True)

print(result.stdout)
if result.stderr:
    print("Errors:", result.stderr)

print("\n" + "="*60)
print("DEMO COMPLETE!")
print("="*60)
print("\nFiles created:")
print("- extracted_demo.json")
print("- validation_demo.json")
print("\nTo run API:")
print("  uvicorn api.main:app --reload")