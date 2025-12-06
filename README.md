# Invoice QC System

## Schema & Validation Design
### Fields:
- invoice_number: Unique invoice identifier (required)
- invoice_date: Date of invoice (required)
- seller_name: Name of seller (required)
- buyer_name: Name of buyer (required)
- gross_total: Total amount including tax (required)
- ... [list all fields]

### Validation Rules:
1. **Completeness Rules**:
   - Invoice number, date, seller, buyer, gross total are required
   - Rationale: Essential for invoice processing

2. **Format Rules**:
   - Dates must be in YYYY-MM-DD, DD/MM/YYYY, etc.
   - Currency must be valid (USD, EUR, GBP, etc.)
   - Rationale: Data consistency

3. **Business Rules**:
   - gross_total ≈ net_total + tax_amount (1% tolerance)
   - line_total ≈ quantity × unit_price (1% tolerance)
   - due_date must be after invoice_date
   - Rationale: Accounting accuracy

4. **Anomaly Rules**:
   - No duplicate invoices
   - Amounts within reasonable limits
   - Rationale: Fraud detection

## Architecture
[Add your architecture explanation]

## Setup & Installation
[Add setup instructions]

## Usage Examples
[Add CLI and API examples]

## AI Usage Notes
- Used ChatGPT for debugging Windows encoding issues
- Used for regex pattern suggestions
- Used for FastAPI scaffolding
- [Add example where AI suggestion was wrong]

## Assumptions & Limitations
- Assumes invoices have clear text (not scanned images)
- Limited to predefined regex patterns
- Line item extraction is basic
# Invoice Quality Control System

A complete system for extracting, validating, and managing invoice data from PDFs and text files.

## 🚀 Quick Start

### Installation
```bash
pip install -r requirements.txt