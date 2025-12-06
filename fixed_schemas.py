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
    
    @validator('net_total', 'tax_amount')
    def validate_non_negative(cls, v):
        """Validate that if provided, amounts are non-negative."""
        if v is not None and v < 0:
            raise ValueError(f'Amount cannot be negative: {v}')
        return v
    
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
    
    class Config:
        extra = 'allow'

# Test
if __name__ == "__main__":
    # Test 1: Full invoice
    test_data_full = {
        "invoice_number": "TEST-001",
        "invoice_date": "2024-01-15",
        "seller_name": "Test Company",
        "buyer_name": "Test Customer",
        "currency": "USD",
        "net_total": 1000.0,
        "tax_amount": 100.0,
        "gross_total": 1100.0,
        "line_items": [
            {
                "description": "Test Item",
                "quantity": 10,
                "unit_price": 100.0,
                "line_total": 1000.0
            }
        ]
    }
    
    # Test 2: Minimal invoice (like extracted data)
    test_data_minimal = {
        "invoice_number": "TEST-002",
        "invoice_date": "2024-01-15",
        "seller_name": "Test Company",
        "buyer_name": "Test Customer",
        "gross_total": 1000.0
    }
    
    try:
        invoice_full = Invoice(**test_data_full)
        print("[OK] Full invoice validation successful!")
        print(f"   Invoice: {invoice_full.invoice_number}")
        print(f"   Total: ${invoice_full.gross_total}")
    except Exception as e:
        print(f"[ERROR] Full invoice failed: {e}")
    
    print()
    
    try:
        invoice_minimal = Invoice(**test_data_minimal)
        print("[OK] Minimal invoice validation successful!")
        print(f"   Invoice: {invoice_minimal.invoice_number}")
        print(f"   Total: ${invoice_minimal.gross_total}")
    except Exception as e:
        print(f"[ERROR] Minimal invoice failed: {e}")