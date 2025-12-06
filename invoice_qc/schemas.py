from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import datetime

class LineItem(BaseModel):
    """Model for individual line items in an invoice."""
    description: str
    quantity: float = Field(ge=0.0)
    unit_price: float = Field(ge=0.0)
    line_total: float = Field(ge=0.0)
    
    @validator('line_total')
    def validate_line_total(cls, v, values):
        """Validate that line_total = quantity * unit_price (with tolerance)."""
        if 'quantity' in values and 'unit_price' in values:
            expected = values['quantity'] * values['unit_price']
            tolerance = expected * 0.01  # 1% tolerance
            if abs(v - expected) > tolerance:
                raise ValueError(f'Line total {v} does not match quantity * unit_price ({expected})')
        return v

class Invoice(BaseModel):
    """Main invoice model with validation rules."""
    # Required fields
    invoice_number: str
    invoice_date: str
    seller_name: str
    buyer_name: str
    gross_total: float = Field(ge=0.0)
    
    # Optional fields with defaults
    currency: str = "USD"
    net_total: Optional[float] = Field(default=None)
    tax_amount: Optional[float] = Field(default=None)
    line_items: List[LineItem] = []
    
    # Additional optional fields
    due_date: Optional[str] = None
    seller_address: Optional[str] = None
    seller_tax_id: Optional[str] = None
    buyer_address: Optional[str] = None
    buyer_tax_id: Optional[str] = None
    payment_terms: Optional[str] = None
    source_file: Optional[str] = None
    extraction_confidence: Optional[float] = None
    
    @validator('invoice_number')
    def validate_invoice_number(cls, v):
        """Validate invoice number format."""
        if not v or len(v.strip()) == 0:
            raise ValueError('Invoice number cannot be empty')
        return v.strip()
    
    @validator('invoice_date', 'due_date')
    def validate_date_format(cls, v):
        """Validate date formats."""
        if v is None:
            return v
            
        # Try multiple date formats
        date_formats = ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%d-%m-%Y', '%Y/%m/%d']
        
        for fmt in date_formats:
            try:
                datetime.strptime(v, fmt)
                return v
            except ValueError:
                continue
        
        raise ValueError(f'Invalid date format: {v}. Expected formats: {date_formats}')
    
    @validator('gross_total')
    def validate_totals(cls, v, values):
        """Validate that gross_total = net_total + tax_amount (if both present)."""
        net_total = values.get('net_total')
        tax_amount = values.get('tax_amount')
        
        # Only validate if BOTH net_total and tax_amount are provided and not None
        if net_total is not None and tax_amount is not None:
            expected = net_total + tax_amount
            tolerance = expected * 0.01  # 1% tolerance
            if abs(v - expected) > tolerance:
                raise ValueError(f'Gross total {v} does not match net_total + tax_amount ({expected})')
        return v
    
    @validator('net_total', 'tax_amount')
    def validate_non_negative(cls, v):
        """Validate that if provided, amounts are non-negative."""
        if v is not None and v < 0:
            raise ValueError(f'Amount cannot be negative: {v}')
        return v
    
    @validator('due_date')
    def validate_due_date(cls, v, values):
        """Validate due date is after invoice date."""
        if v is None or 'invoice_date' not in values:
            return v
            
        try:
            # Try to parse dates
            date_formats = ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%d-%m-%Y']
            
            invoice_date = None
            due_date = None
            
            for fmt in date_formats:
                try:
                    invoice_date = datetime.strptime(values['invoice_date'], fmt)
                    break
                except ValueError:
                    continue
            
            for fmt in date_formats:
                try:
                    due_date = datetime.strptime(v, fmt)
                    break
                except ValueError:
                    continue
            
            if invoice_date and due_date:
                if due_date < invoice_date:
                    raise ValueError(f'Due date ({v}) cannot be before invoice date ({values["invoice_date"]})')
        
        except:
            pass  # If date parsing fails, skip this validation
        
        return v
    
    class Config:
        extra = 'allow'  # Allow extra fields from extraction