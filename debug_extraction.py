"""
Debug PDF extraction
"""
import json
from invoice_qc.extractor import InvoiceExtractor

extractor = InvoiceExtractor()

# Test extraction on each PDF
pdf_files = ['invoices/invoice_1.pdf', 'invoices/invoice_2.pdf', 'invoices/invoice_3.pdf', 'invoices/test1.pdf']

for pdf_file in pdf_files:
    print(f"\n{'='*60}")
    print(f"Processing: {pdf_file}")
    print('='*60)
    
    data, confidence = extractor.extract_from_pdf(pdf_file)
    
    print(f"Confidence: {confidence}")
    print("Extracted data:")
    print(json.dumps(data, indent=2))
    
    # Check required fields
    required = ['invoice_number', 'invoice_date', 'seller_name', 'buyer_name', 'gross_total']
    missing = [field for field in required if field not in data or not data[field]]
    
    if missing:
        print(f"\n❌ Missing fields: {missing}")
    else:
        print(f"\n✅ All required fields found!")