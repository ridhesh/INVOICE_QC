"""
Run CLI command with fresh imports.
"""
import sys
import subprocess

print("Running CLI command with fresh Python process...")

cmd = [sys.executable, "-m", "invoice_qc.cli", "validate", 
       "--input", "test_validation_fix.json", 
       "--report", "fresh_cli_report.json"]

print(f"Command: {' '.join(cmd)}")

result = subprocess.run(cmd, capture_output=True, text=True)

print(f"\nExit code: {result.returncode}")
print(f"\nStdout:\n{result.stdout}")

if result.stderr:
    print(f"\nStderr:\n{result.stderr}")

# Check the report
if os.path.exists('fresh_cli_report.json'):
    print("\n" + "="*60)
    print("Report contents:")
    import json
    with open('fresh_cli_report.json', 'r') as f:
        report = json.load(f)
    
    summary = report.get('summary', {})
    print(f"Total: {summary.get('total_invoices')}")
    print(f"Valid: {summary.get('valid_invoices')}")
    print(f"Invalid: {summary.get('invalid_invoices')}")