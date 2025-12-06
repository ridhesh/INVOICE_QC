"""
Create test JSON data files.
"""
import json

print("Creating test data files...")

# Create test_invoice.json
test_invoice = [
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

with open('test_invoice.json', 'w') as f:
    json.dump(test_invoice, f, indent=2)
print("✅ Created: test_invoice.json")

# Create test_data.json
test_data = [
    {
        "invoice_number": "INV-2024-001",
        "invoice_date": "2024-01-15",
        "seller_name": "ACME Corporation",
        "buyer_name": "Tech Solutions Ltd",
        "currency": "USD",
        "net_total": 1000.00,
        "tax_amount": 100.00,
        "gross_total": 1100.00
    },
    {
        "invoice_number": "INV-2024-002",
        "invoice_date": "2024-02-20",
        "seller_name": "Global Suppliers",
        "buyer_name": "Retail World",
        "gross_total": 2450.75
    }
]

with open('test_data.json', 'w') as f:
    json.dump(test_data, f, indent=2)
print("✅ Created: test_data.json")

# Create quick_test.json
quick_test = [
    {
        "invoice_number": "QUICK-TEST-001",
        "invoice_date": "2024-01-15",
        "seller_name": "Quick Test Co",
        "buyer_name": "Quick Customer",
        "currency": "USD",
        "net_total": 900.0,
        "tax_amount": 100.0,
        "gross_total": 1000.0
    }
]

with open('quick_test.json', 'w') as f:
    json.dump(quick_test, f, indent=2)
print("✅ Created: quick_test.json")

print("\n✅ All test data files created!")