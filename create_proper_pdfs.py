"""
Create proper, valid PDFs for testing.
"""
import os
from fpdf import FPDF

print("Creating proper test PDFs...")

# Create invoices directory
os.makedirs('invoices', exist_ok=True)

# Create very simple, valid PDFs
def create_simple_pdf(filename, content):
    """Create a simple valid PDF with text."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Add content
    for line in content:
        pdf.cell(200, 10, txt=line, ln=1)
    
    pdf.output(filename)
    print(f"Created: {filename}")

# Create 3 test PDFs with simple invoice-like content
pdf1_content = [
    "INVOICE",
    "",
    "Invoice Number: INV-2024-001",
    "Date: 2024-01-15",
    "Seller: ACME Corporation",
    "Buyer: Tech Solutions Ltd",
    "",
    "Total Amount: $1500.00"
]

pdf2_content = [
    "INVOICE",
    "",
    "Invoice Number: INV-2024-002",
    "Date: 2024-02-20",
    "Seller: Global Suppliers Inc",
    "Buyer: Retail World Corp",
    "",
    "Total Amount: $2450.75"
]

pdf3_content = [
    "INVOICE",
    "",
    "Invoice Number: INV-2024-003",
    "Date: 2024-03-10",
    "Seller: Office Supplies Co",
    "Buyer: Business Solutions Inc",
    "",
    "Total: $890.50"
]

create_simple_pdf("invoices/invoice_1.pdf", pdf1_content)
create_simple_pdf("invoices/invoice_2.pdf", pdf2_content)
create_simple_pdf("invoices/invoice_3.pdf", pdf3_content)

print("\n✅ 3 test PDFs created successfully!")