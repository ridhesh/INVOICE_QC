"""
Simple CLI for testing.
"""
import argparse
import json
import sys

def main():
    parser = argparse.ArgumentParser(description="Invoice QC System")
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate invoices')
    validate_parser.add_argument('--input', required=True, help='Input JSON file')
    validate_parser.add_argument('--output', help='Output report file')
    
    args = parser.parse_args()
    
    if args.command == 'validate':
        try:
            with open(args.input, 'r') as f:
                invoices = json.load(f)
            
            # Use minimal validator
            from minimal_validator import MinimalInvoiceValidator
            validator = MinimalInvoiceValidator()
            result = validator.validate_batch(invoices)
            
            # Print summary
            summary = result['summary']
            print(f"[OK] Validated {summary['total_invoices']} invoices")
            print(f"Valid: {summary['valid_invoices']}")
            print(f"Invalid: {summary['invalid_invoices']}")
            print(f"Success rate: {summary['validation_rate']:.1%}")
            
            # Save if output specified
            if args.output:
                with open(args.output, 'w') as f:
                    json.dump(result, f, indent=2)
                print(f"Report saved to: {args.output}")
            
            # Exit with error code if invalid invoices
            if summary['invalid_invoices'] > 0:
                sys.exit(1)
                
        except Exception as e:
            print(f"[ERROR] {e}")
            sys.exit(1)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()