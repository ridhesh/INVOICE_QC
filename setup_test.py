import os
from fpdf import FPDF
import json

print("Setting up test environment...")

# Create invoices directory
os.makedirs('invoices', exist_ok=True)

# Create sample PDFs with better formatting for extraction
sample_invoices = [
    {
        'number': 'INV-001',
        'date': '2024-01-15',
        'seller': 'ACME Corporation',
        'buyer': 'Tech Solutions Ltd',
        'total': 1500.00
    },
    {
        'number': 'INV-002',
        'date': '2024-01-20', 
        'seller': 'Global Suppliers Inc',
        'buyer': 'Retail World Corp',
        'total': 2450.75
    },
    {
        'number': 'INV-003',
        'date': '2024-01-25',
        'seller': 'Office Supplies Company',
        'buyer': 'Business Solutions Inc',
        'total': 890.50
    }
]

for i, inv in enumerate(sample_invoices):
    pdf = FPDF()
    pdf.add_page()
    
    # Add invoice header
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'INVOICE', 0, 1, 'C')
    pdf.ln(10)
    
    # Add invoice details in format that matches regex patterns
    pdf.set_font('Arial', '', 12)
    pdf.cell(50, 10, f"Invoice Number: {inv['number']}", 0, 1)
    pdf.cell(50, 10, f"Date: {inv['date']}", 0, 1)
    pdf.cell(50, 10, f"Seller: {inv['seller']}", 0, 1)
    pdf.cell(50, 10, f"Buyer: {inv['buyer']}", 0, 1)
    pdf.ln(10)
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(50, 10, f"Total Amount: ${inv['total']:,.2f}", 0, 1)
    
    filename = f"invoices/invoice_{i+1}.pdf"
    pdf.output(filename)
    print(f"Created: {filename}")

# Create test JSON data
test_json = [
    {
        "invoice_number": "INV-2024-001",
        "invoice_date": "2024-01-15",
        "seller_name": "ACME Corporation",
        "buyer_name": "Tech Solutions Ltd",
        "currency": "USD",
        "net_total": 1000.00,
        "tax_amount": 100.00,
        "gross_total": 1100.00
    }
]

with open('test_invoice.json', 'w') as f:
    json.dump(test_json, f, indent=2)

print("\nCreated: test_invoice.json")
print("\n✅ Setup complete! You can now run:")
print("  python -m invoice_qc.cli extract --pdf-dir invoices --output extracted.json")
print("  python simple_api.py")
print("\nOr run the quick test:")
print("  python simple_cli.py validate --input test_invoice.json --output test_report.json")