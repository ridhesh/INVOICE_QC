"""
Simple working API for Invoice QC.
"""
from fastapi import FastAPI, HTTPException
from typing import List
import uvicorn

app = FastAPI(title="Invoice QC API", version="1.0.0")

# Use the minimal validator directly
try:
    # Try to import minimal_validator if it exists
    from minimal_validator import MinimalInvoiceValidator
    validator = MinimalInvoiceValidator()
except ImportError:
    # Fallback: Create a simple validator
    class MinimalInvoiceValidator:
        def validate_batch(self, invoices):
            # Simple validation logic
            results = []
            for inv in invoices:
                required_fields = ['invoice_number', 'invoice_date', 'seller_name', 'buyer_name', 'gross_total']
                has_all_fields = all(field in inv for field in required_fields)
                results.append({
                    "invoice_id": inv.get('invoice_number', 'unknown'),
                    "is_valid": has_all_fields,
                    "errors": [] if has_all_fields else ["missing_required_fields"]
                })
            
            return {
                "summary": {
                    "total_invoices": len(invoices),
                    "valid_invoices": sum(1 for r in results if r['is_valid']),
                    "invalid_invoices": sum(1 for r in results if not r['is_valid']),
                    "validation_rate": sum(1 for r in results if r['is_valid']) / len(invoices) if invoices else 0
                },
                "results": results
            }
    
    validator = MinimalInvoiceValidator()

@app.get("/")
async def root():
    return {
        "service": "Invoice QC API",
        "version": "1.0.0",
        "endpoints": {
            "GET /": "API information",
            "GET /health": "Health check",
            "GET /test": "Test endpoint",
            "POST /validate": "Validate invoices",
            "GET /docs": "Interactive API docs (Swagger UI)",
            "GET /redoc": "Alternative API docs"
        }
    }

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "invoice-qc"}

@app.get("/test")
async def test():
    """Test with sample data."""
    sample_invoice = {
        "invoice_number": "TEST-001",
        "invoice_date": "2024-01-15",
        "seller_name": "Test Company",
        "buyer_name": "Test Customer",
        "gross_total": 1000.00
    }
    
    result = validator.validate_batch([sample_invoice])
    return {
        "message": "Test successful",
        "result": result
    }

@app.post("/validate")
async def validate_invoices(invoices: List[dict]):
    """Validate a list of invoices."""
    if not invoices:
        raise HTTPException(status_code=400, detail="No invoices provided")
    
    result = validator.validate_batch(invoices)
    return result

if __name__ == "__main__":
    print("="*60)
    print("Starting Invoice QC API on http://127.0.0.1:8001")  # Changed to port 8001
    print("="*60)
    print("\nAvailable endpoints:")
    print("  • GET  /           - API information")
    print("  • GET  /health     - Health check")
    print("  • GET  /test       - Test validation")
    print("  • POST /validate   - Validate invoices")
    print("  • GET  /docs       - Interactive API documentation (Swagger UI)")
    print("  • GET  /redoc      - Alternative API documentation")
    print("\nPress Ctrl+C to stop")
    print("="*60)
    uvicorn.run(app, host="127.0.0.1", port=8001, reload=False)  # Changed port