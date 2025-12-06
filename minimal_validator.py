"""
Minimal validator for invoice data.
"""
import json
from typing import List, Dict, Any

class MinimalInvoiceValidator:
    """Simple invoice validator without dependencies."""
    
    def __init__(self):
        self.required_fields = [
            'invoice_number',
            'invoice_date',
            'seller_name',
            'buyer_name',
            'gross_total'
        ]
    
    def validate_invoice(self, invoice: Dict[str, Any]) -> tuple:
        """Validate a single invoice."""
        errors = []
        
        # Check required fields
        for field in self.required_fields:
            if field not in invoice or not invoice[field]:
                errors.append(f"missing_required_field: {field}")
        
        # Check that gross_total is a number
        if 'gross_total' in invoice:
            try:
                total = float(invoice['gross_total'])
                if total <= 0:
                    errors.append("business_rule: gross_total_must_be_positive")
                if total > 1000000:  # Reasonable maximum
                    errors.append("business_rule: gross_total_too_large")
            except (ValueError, TypeError):
                errors.append("validation_error: gross_total_not_a_number")
        
        return len(errors) == 0, errors
    
    def validate_batch(self, invoices: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Validate a batch of invoices."""
        results = []
        error_counts = {}
        
        for invoice in invoices:
            invoice_id = invoice.get('invoice_number', 'unknown')
            is_valid, errors = self.validate_invoice(invoice)
            
            result = {
                "invoice_id": invoice_id,
                "is_valid": is_valid,
                "errors": errors
            }
            results.append(result)
            
            # Count errors
            for error in errors:
                error_counts[error] = error_counts.get(error, 0) + 1
        
        # Calculate summary
        valid_count = sum(1 for r in results if r['is_valid'])
        
        summary = {
            "total_invoices": len(invoices),
            "valid_invoices": valid_count,
            "invalid_invoices": len(invoices) - valid_count,
            "validation_rate": valid_count / len(invoices) if invoices else 0,
            "error_counts": error_counts
        }
        
        return {
            "summary": summary,
            "results": results
        }


def main():
    """Test the minimal validator."""
    print("Testing Minimal Invoice Validator")
    print("="*60)
    
    validator = MinimalInvoiceValidator()
    
    # Test cases
    test_cases = [
        {
            "invoice_number": "TEST-001",
            "invoice_date": "2024-01-15",
            "seller_name": "Test Company",
            "buyer_name": "Test Customer",
            "gross_total": 1000.0
        },
        {
            "invoice_number": "TEST-002",
            "seller_name": "Missing Fields Inc",
            "buyer_name": "Customer",
            # Missing invoice_date and gross_total
        }
    ]
    
    result = validator.validate_batch(test_cases)
    
    print("Validation Results:")
    print(json.dumps(result, indent=2))
    
    return result


if __name__ == "__main__":
    main()