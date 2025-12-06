"""
Standalone invoice validator that doesn't need complex dependencies.
"""
import json
from datetime import datetime
from typing import List, Dict, Tuple

class StandaloneInvoiceValidator:
    """Validates invoices with basic rules."""
    
    def __init__(self):
        self.required_fields = ['invoice_number', 'invoice_date', 'seller_name', 'buyer_name', 'gross_total']
        self.valid_currencies = ['USD', 'EUR', 'GBP', 'INR', 'CAD', 'AUD']
    
    def validate_invoice(self, invoice: Dict) -> Tuple[bool, List[str]]:
        """Validate a single invoice."""
        errors = []
        
        # Check required fields
        for field in self.required_fields:
            if field not in invoice or not invoice[field]:
                errors.append(f"missing_field: {field}")
        
        # Check currency if present
        if 'currency' in invoice and invoice['currency']:
            if invoice['currency'].upper() not in self.valid_currencies:
                errors.append(f"invalid_currency: {invoice['currency']}")
        
        # Check date format if present
        if 'invoice_date' in invoice and invoice['invoice_date']:
            try:
                datetime.strptime(invoice['invoice_date'], '%Y-%m-%d')
            except ValueError:
                errors.append(f"invalid_date_format: {invoice['invoice_date']}")
        
        # Check totals if present
        if all(k in invoice for k in ['gross_total', 'net_total', 'tax_amount']):
            expected = invoice['net_total'] + invoice['tax_amount']
            tolerance = expected * 0.01
            if abs(invoice['gross_total'] - expected) > tolerance:
                errors.append(f"totals_mismatch: gross_total != net_total + tax_amount")
        
        return len(errors) == 0, errors
    
    def validate_batch(self, invoices: List[Dict]) -> Dict:
        """Validate a batch of invoices."""
        results = []
        error_counts = {}
        
        for idx, invoice in enumerate(invoices):
            invoice_id = invoice.get('invoice_number', f'invoice_{idx}')
            is_valid, errors = self.validate_invoice(invoice)
            
            results.append({
                "invoice_id": invoice_id,
                "is_valid": is_valid,
                "errors": errors
            })
            
            # Count errors
            for error in errors:
                error_counts[error] = error_counts.get(error, 0) + 1
        
        valid_count = sum(1 for r in results if r['is_valid'])
        
        return {
            "summary": {
                "total_invoices": len(invoices),
                "valid_invoices": valid_count,
                "invalid_invoices": len(invoices) - valid_count,
                "validation_rate": valid_count / len(invoices) if invoices else 0,
                "error_counts": error_counts
            },
            "results": results
        }

# Test the standalone validator
if __name__ == "__main__":
    validator = StandaloneInvoiceValidator()
    
    test_invoices = [
        {
            "invoice_number": "TEST-001",
            "invoice_date": "2024-01-15",
            "seller_name": "Test Company",
            "buyer_name": "Test Customer",
            "currency": "USD",
            "net_total": 1000.0,
            "tax_amount": 100.0,
            "gross_total": 1100.0
        }
    ]
    
    result = validator.validate_batch(test_invoices)
    print("Standalone Validator Test:")
    print(json.dumps(result, indent=2))