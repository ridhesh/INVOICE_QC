from fpdf import FPDF
import os

# Create invoices directory if it doesn't exist
os.makedirs('invoices', exist_ok=True)

# Sample invoice data
sample_invoices = [
    {
        'number': 'INV-001',
        'date': '2024-01-15',
        'seller': 'ACME Corp',
        'buyer': 'Tech Solutions Ltd',
        'total': 1500.00
    },
    {
        'number': 'INV-002', 
        'date': '2024-01-20',
        'seller': 'Global Suppliers',
        'buyer': 'Retail World',
        'total': 2450.75
    },
    {
        'number': 'INV-003',
        'date': '2024-01-25',
        'seller': 'Office Supplies Co',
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
    
    pdf.set_font('Arial', '', 12)
    pdf.ln(10)
    
    # Add invoice details
    pdf.cell(50, 10, f"Invoice Number: {inv['number']}", 0, 1)
    pdf.cell(50, 10, f"Date: {inv['date']}", 0, 1)
    pdf.cell(50, 10, f"Seller: {inv['seller']}", 0, 1)
    pdf.cell(50, 10, f"Buyer: {inv['buyer']}", 0, 1)
    pdf.ln(10)
    pdf.cell(50, 10, f"Total Amount: ${inv['total']:,.2f}", 0, 1)
    
    # Save PDF
    filename = f"invoices/invoice_{i+1}.pdf"
    pdf.output(filename)
    print(f"Created: {filename}")

print("\nTest PDFs created successfully!")