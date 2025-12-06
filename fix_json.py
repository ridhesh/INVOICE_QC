import json 

invoice_data = [ 
    { 
        "invoice_number": "INV-2024-001", 
        "invoice_date": "2024-01-15", 
        "due_date": "2024-02-15", 
        "seller_name": "ACME Corporation", 
        "seller_address": "123 Business St, New York, NY", 
        "seller_tax_id": "123-45-6789", 
        "buyer_name": "Tech Solutions Ltd", 
        "buyer_address": "456 Tech Ave, San Francisco, CA", 
        "buyer_tax_id": "987-65-4321", 
        "currency": "USD", 
        "net_total": 999.99, 
        "tax_amount": 100.01, 
        "gross_total": 1100.00, 
        "payment_terms": "Net 30", 
        "line_items": [ 
            { 
                "description": "Software License", 
                "quantity": 1, 
                "unit_price": 899.99, 
                "line_total": 899.99 
            }, 
            { 
                "description": "Support Services", 
                "quantity": 2, 
                "unit_price": 50.00, 
                "line_total": 100.00 
            } 
        ], 
        "source_file": "test_invoice.pdf", 
        "extraction_confidence": 0.95 
    } 
] 

with open('test_invoice.json', 'w', encoding='utf-8') as f: 
    json.dump(invoice_data, f, indent=2, ensure_ascii=False) 

print("Created valid test_invoice.json")