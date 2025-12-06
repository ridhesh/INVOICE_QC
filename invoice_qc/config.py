from typing import Dict, List
import re

# SIMPLE AND RELIABLE Regex patterns for field extraction
FIELD_PATTERNS: Dict[str, List[str]] = {
    'invoice_number': [
        r'Invoice Number:\s*([^\n]+)',
        r'Invoice No\.?:\s*([^\n]+)',
        r'INV[-\s]*([A-Z0-9\-]+)'
    ],
    'invoice_date': [
        r'Date:\s*([^\n]+)',
        r'Invoice Date:\s*([^\n]+)',
        r'(\d{4}-\d{2}-\d{2})'
    ],
    'seller_name': [
        r'Seller:\s*([^\n]+)',
        r'From:\s*([^\n]+)'
    ],
    'buyer_name': [
        r'Buyer:\s*([^\n]+)',
        r'To:\s*([^\n]+)',
        r'Bill To:\s*([^\n]+)'
    ],
    'gross_total': [
        r'Total Amount:\s*\$([\d,]+\.?\d*)',
        r'Total:\s*\$([\d,]+\.?\d*)',
        r'Amount:\s*\$([\d,]+\.?\d*)'
    ]
}

# Validation rules configuration
VALIDATION_RULES = {
    'required_fields': [
        'invoice_number',
        'invoice_date', 
        'seller_name',
        'buyer_name',
        'gross_total'
    ],
    'valid_currencies': ['USD', 'EUR', 'GBP', 'INR', 'CAD', 'AUD', 'JPY'],
    'date_format': ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%d-%m-%Y'],
    'max_line_items': 100,
    'max_total_amount': 1000000.0,
    'tolerance_percentage': 0.01
}