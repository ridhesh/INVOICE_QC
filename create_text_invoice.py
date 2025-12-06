"""
Create text invoice for testing.
"""
import os

# Create invoices directory if it doesn't exist
os.makedirs('invoices', exist_ok=True)

# Create a simple text invoice
invoice_text = """INVOICE

Invoice Number: INV-TEXT-001
Date: 2024-01-15
Seller: Test Company
Buyer: Test Customer

Total: $1234.56"""

with open('invoices/invoice_text.txt', 'w', encoding='utf-8') as f:
    f.write(invoice_text)

print("Created: invoices/invoice_text.txt")

# Also create a simple PDF invoice
try:
    from fpdf import FPDF
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    lines = invoice_text.split('\n')
    for line in lines:
        pdf.cell(200, 10, txt=line, ln=1)
    
    pdf.output("invoices/invoice_simple.pdf")
    print("Created: invoices/invoice_simple.pdf")
except ImportError:
    print("Note: FPDF not installed, skipping PDF creation")
    print("Install with: pip install fpdf")