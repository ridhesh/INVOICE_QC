import argparse
import json
import sys
import os
from pathlib import Path

try:
    from .extractor import InvoiceExtractor
    from .validator import InvoiceValidator
except ImportError:
    # For direct execution
    from extractor import InvoiceExtractor
    from validator import InvoiceValidator

def extract_command(args):
    """Extract invoices from PDFs."""
    print(f"[EXTRACT] Extracting invoices from: {args.pdf_dir}")
    
    if not os.path.exists(args.pdf_dir):
        print(f"[ERROR] Directory '{args.pdf_dir}' not found")
        sys.exit(1)
    
    extractor = InvoiceExtractor()
    
    try:
        invoices = extractor.extract_from_folder(args.pdf_dir)
    except Exception as e:
        print(f"[ERROR] Extraction failed: {e}")
        sys.exit(1)
    
    if not invoices:
        print("[WARNING] No invoices could be extracted")
        sys.exit(0)
    
    # Save to JSON
    try:
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(invoices, f, indent=2, default=str)
    except Exception as e:
        print(f"[ERROR] Failed to save output: {e}")
        sys.exit(1)
    
    print(f"[OK] Extracted {len(invoices)} invoices")
    print(f"[OK] Saved to: {args.output}")
    
    # Calculate average confidence
    total_conf = sum(inv.get('extraction_confidence', 0) for inv in invoices)
    avg_conf = total_conf / len(invoices) if invoices else 0
    print(f"Average confidence: {avg_conf:.1%}")

def validate_command(args):
    """Validate extracted invoices."""
    print(f"[VALIDATE] Validating invoices from: {args.input}")
    
    if not os.path.exists(args.input):
        print(f"[ERROR] File '{args.input}' not found")
        sys.exit(1)
    
    # Load invoices
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            invoices = json.load(f)
    except Exception as e:
        print(f"[ERROR] Failed to load input file: {e}")
        sys.exit(1)
    
    if not invoices:
        print("[WARNING] No invoices to validate")
        sys.exit(0)
    
    validator = InvoiceValidator(strict_mode=args.strict)
    
    try:
        result = validator.validate_batch(invoices)
    except Exception as e:
        print(f"[ERROR] Validation failed: {e}")
        sys.exit(1)
    
    # Save report
    output_file = args.report or 'validation_report.json'
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, default=str)
    except Exception as e:
        print(f"[ERROR] Failed to save report: {e}")
        sys.exit(1)
    
    # Print summary
    summary = result['summary']
    print(f"[OK] Validated {summary['total_invoices']} invoices")
    print(f"Valid: {summary['valid_invoices']}")
    print(f"Invalid: {summary['invalid_invoices']}")
    print(f"Success rate: {summary['validation_rate']:.1%}")
    
    if summary['error_counts']:
        print("\n[ERRORS] Errors found:")
        for error, count in list(summary['error_counts'].items())[:5]:
            if ':' in error:  # Show only main error types
                error_display = error.split(':')[0]
                print(f"   - {error_display}: {count}")
    
    print(f"\nReport saved to: {output_file}")
    
    # Exit with error code if invalid invoices
    if summary['invalid_invoices'] > 0:
        sys.exit(1)

def full_run_command(args):
    """Extract and validate in one command."""
    print("[FULL RUN] Invoice QC - Full Processing")
    print("="*40)
    
    # Step 1: Extract
    print(f"\n[1/2] Extracting from: {args.pdf_dir}")
    extractor = InvoiceExtractor()
    
    try:
        invoices = extractor.extract_from_folder(args.pdf_dir)
    except Exception as e:
        print(f"[ERROR] Extraction failed: {e}")
        sys.exit(1)
    
    if not invoices:
        print("[WARNING] No invoices could be extracted")
        sys.exit(0)
    
    print(f"[OK] Extracted {len(invoices)} invoices")
    
    # Step 2: Validate
    print(f"\n[2/2] Validating invoices...")
    validator = InvoiceValidator(strict_mode=args.strict)
    
    try:
        result = validator.validate_batch(invoices)
    except Exception as e:
        print(f"[ERROR] Validation failed: {e}")
        sys.exit(1)
    
    # Save report
    output_file = args.report or 'full_report.json'
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, default=str)
    except Exception as e:
        print(f"[ERROR] Failed to save report: {e}")
        sys.exit(1)
    
    # Print results
    summary = result['summary']
    print("\n" + "="*40)
    print("FINAL RESULTS")
    print("="*40)
    print(f"• Total invoices: {summary['total_invoices']}")
    print(f"• Valid: {summary['valid_invoices']}")
    print(f"• Invalid: {summary['invalid_invoices']}")
    print(f"• Success rate: {summary['validation_rate']:.1%}")
    
    if summary['invalid_invoices'] == 0:
        print("\n[OK] All invoices are valid!")
        sys.exit(0)
    else:
        print(f"\n[ERROR] Found {summary['invalid_invoices']} invalid invoices")
        sys.exit(1)

def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Invoice Quality Control System",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # Extract command
    extract_parser = subparsers.add_parser('extract', help='Extract invoices from PDFs')
    extract_parser.add_argument('--pdf-dir', required=True, help='Folder with PDF invoices')
    extract_parser.add_argument('--output', default='extracted.json', help='Output JSON file')
    extract_parser.set_defaults(func=extract_command)
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate extracted invoices')
    validate_parser.add_argument('--input', required=True, help='Input JSON file')
    validate_parser.add_argument('--report', help='Output report file (default: validation_report.json)')
    validate_parser.add_argument('--strict', action='store_true', help='Enable strict validation mode')
    validate_parser.set_defaults(func=validate_command)
    
    # Full run command
    full_parser = subparsers.add_parser('full-run', help='Extract and validate')
    full_parser.add_argument('--pdf-dir', required=True, help='Folder with PDF invoices')
    full_parser.add_argument('--report', help='Output report file (default: full_report.json)')
    full_parser.add_argument('--strict', action='store_true', help='Enable strict validation mode')
    full_parser.set_defaults(func=full_run_command)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    try:
        args.func(args)
    except KeyboardInterrupt:
        print("\n\n[WARNING] Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Unexpected error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()