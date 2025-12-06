from typing import List, Dict, Tuple, Set, Optional
from datetime import datetime
import re

from .schemas import Invoice, LineItem
from .config import VALIDATION_RULES

class InvoiceValidator:
    """Validates invoices against business rules and schemas."""
    
    def __init__(self, strict_mode: bool = False):
        self.strict_mode = strict_mode
        self.required_fields = VALIDATION_RULES['required_fields']
        self.valid_currencies = VALIDATION_RULES['valid_currencies']
        self.date_formats = VALIDATION_RULES['date_format']
        self.max_total = VALIDATION_RULES['max_total_amount']
        self.tolerance = VALIDATION_RULES['tolerance_percentage']
        
        # Track seen invoices for duplicate detection
        self.seen_invoices: Set[str] = set()
    
    def validate_invoice(self, invoice_data: Dict) -> Tuple[bool, List[str]]:
        """Validate a single invoice against all rules."""
        errors = []
        
        try:
            # 1. Parse with Pydantic model (includes basic validation)
            invoice = Invoice(**invoice_data)
            
            # 2. Apply additional business rules
            self._apply_business_rules(invoice, errors)
            
            # 3. Check for duplicates
            duplicate_error = self._check_duplicate(invoice)
            if duplicate_error:
                errors.append(duplicate_error)
            
            # Mark this invoice as seen
            invoice_key = f"{invoice.invoice_number}_{invoice.seller_name}_{invoice.invoice_date}"
            self.seen_invoices.add(invoice_key)
            
            return len(errors) == 0, errors
            
        except Exception as e:
            # If Pydantic validation fails, capture those errors
            error_msg = f"validation_error: {str(e)}"
            return False, [error_msg]
    
    def _apply_business_rules(self, invoice: Invoice, errors: List[str]):
        """Apply business-specific validation rules."""
        
        # Rule 1: Validate line items sum matches net total (if we have line items AND net_total is provided)
        if invoice.line_items and invoice.net_total is not None:
            line_items_total = sum(item.line_total for item in invoice.line_items)
            tolerance_amount = invoice.net_total * self.tolerance
            
            if abs(line_items_total - invoice.net_total) > tolerance_amount:
                errors.append(f"business_rule: line_items_total_mismatch (expected: {invoice.net_total}, actual: {line_items_total})")
        
        # Rule 2: Validate tax calculation is reasonable (if both tax_amount and net_total are provided and > 0)
        if (invoice.tax_amount is not None and invoice.tax_amount > 0 and 
            invoice.net_total is not None and invoice.net_total > 0):
            tax_rate = invoice.tax_amount / invoice.net_total
            if tax_rate > 0.5:  # Tax rate > 50% is suspicious
                errors.append(f"business_rule: suspicious_tax_rate ({tax_rate:.2%})")
        
        # Rule 3: Validate due date is reasonable (within 1 year)
        if invoice.due_date and invoice.invoice_date:
            try:
                inv_date = self._parse_date(invoice.invoice_date)
                due_date = self._parse_date(invoice.due_date)
                
                if inv_date and due_date:
                    days_difference = (due_date - inv_date).days
                    if days_difference > 365:  # More than 1 year
                        errors.append(f"business_rule: due_date_too_far ({days_difference} days)")
                    elif days_difference < 0:
                        errors.append(f"business_rule: due_date_before_invoice")
            except:
                pass  # Date parsing errors are already caught by Pydantic
        
        # Rule 4: Validate amounts are reasonable
        if invoice.gross_total > self.max_total:
            errors.append(f"business_rule: amount_exceeds_max (${invoice.gross_total} > ${self.max_total})")
        
        # Rule 5: Validate currency is valid
        if invoice.currency.upper() not in self.valid_currencies:
            errors.append(f"business_rule: invalid_currency ({invoice.currency})")
        
        # Rule 6: Check for negative amounts (should be caught by Pydantic, but double-check)
        if invoice.gross_total < 0:
            errors.append("business_rule: negative_gross_total")
        
        # Rule 7: Check if net_total is negative (if provided)
        if invoice.net_total is not None and invoice.net_total < 0:
            errors.append("business_rule: negative_net_total")
        
        # Rule 8: Check if tax_amount is negative (if provided)
        if invoice.tax_amount is not None and invoice.tax_amount < 0:
            errors.append("business_rule: negative_tax_amount")
    
    def _check_duplicate(self, invoice: Invoice) -> Optional[str]:
        """Check for duplicate invoices."""
        invoice_key = f"{invoice.invoice_number}_{invoice.seller_name}_{invoice.invoice_date}"
        
        if invoice_key in self.seen_invoices:
            return f"duplicate_detected: duplicate_invoice ({invoice_key})"
        
        return None
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        """Parse date string using multiple formats."""
        for fmt in self.date_formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        return None
    
    def validate_batch(self, invoices: List[Dict]) -> Dict:
        """
        Validate a batch of invoices and return comprehensive results.
        
        Args:
            invoices: List of invoice dictionaries
            
        Returns:
            Dictionary with validation summary and per-invoice results
        """
        results = []
        error_counts = {}
        self.seen_invoices.clear()  # Reset for each batch
        
        confidence_sum = 0
        confidence_count = 0
        
        for idx, invoice_data in enumerate(invoices):
            # Add index if no invoice number
            invoice_id = invoice_data.get('invoice_number', f'invoice_{idx}')
            
            is_valid, errors = self.validate_invoice(invoice_data)
            
            # Track confidence
            conf = invoice_data.get('extraction_confidence', 0)
            if conf > 0:
                confidence_sum += conf
                confidence_count += 1
            
            result = {
                "invoice_id": invoice_id,
                "source_file": invoice_data.get('source_file', 'unknown'),
                "is_valid": is_valid,
                "errors": errors,
                "extraction_confidence": conf
            }
            results.append(result)
            
            # Count errors
            for error in errors:
                # Extract error type for grouping
                if ':' in error:
                    error_type = error.split(':')[0]
                else:
                    error_type = 'unknown'
                
                error_counts[error_type] = error_counts.get(error_type, 0) + 1
                error_counts[error] = error_counts.get(error, 0) + 1
        
        # Calculate summary
        valid_count = sum(1 for r in results if r['is_valid'])
        avg_confidence = confidence_sum / confidence_count if confidence_count > 0 else 0
        
        summary = {
            "total_invoices": len(invoices),
            "valid_invoices": valid_count,
            "invalid_invoices": len(invoices) - valid_count,
            "validation_rate": valid_count / len(invoices) if invoices else 0,
            "average_confidence": round(avg_confidence, 2),
            "error_counts": error_counts
        }
        
        return {
            "summary": summary,
            "results": results,
            "timestamp": datetime.now().isoformat()
        }