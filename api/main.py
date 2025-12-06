"""
FastAPI application for Invoice QC Service.
"""
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List
import json
import tempfile
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

try:
    from invoice_qc.extractor import InvoiceExtractor
    from invoice_qc.validator import InvoiceValidator
    from invoice_qc.schemas import Invoice
except ImportError:
    print("Warning: Could not import from invoice_qc package")
    # Create simple fallbacks for testing
    class InvoiceExtractor:
        def extract_from_pdf(self, path):
            return {}, 0.0
        def extract_from_folder(self, path):
            return []
    
    class InvoiceValidator:
        def validate_batch(self, invoices):
            return {"summary": {}, "results": []}
    
    class Invoice:
        pass

app = FastAPI(
    title="Invoice QC API",
    description="API for extracting and validating invoice data from PDFs",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
extractor = InvoiceExtractor()
validator = InvoiceValidator()

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "Invoice QC API",
        "version": "1.0.0",
        "endpoints": {
            "GET /health": "Service health check",
            "POST /validate-json": "Validate invoice JSON data",
            "POST /extract-and-validate-pdfs": "Extract from PDFs and validate",
            "GET /schema": "Get invoice schema definition"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "invoice-qc-api"
    }

@app.get("/schema")
async def get_schema():
    """Get the invoice schema definition."""
    try:
        schema = Invoice.schema()
        return {
            "schema": schema,
            "required_fields": ['invoice_number', 'invoice_date', 'seller_name', 'buyer_name', 'gross_total'],
            "valid_currencies": ['USD', 'EUR', 'GBP', 'INR', 'CAD', 'AUD']
        }
    except:
        return {
            "schema": "Not available",
            "required_fields": ['invoice_number', 'invoice_date', 'seller_name', 'buyer_name', 'gross_total'],
            "valid_currencies": ['USD', 'EUR', 'GBP', 'INR', 'CAD', 'AUD']
        }

@app.post("/validate-json")
async def validate_json(invoices: List[dict]):
    """
    Validate a batch of invoice JSON objects.
    
    Request body should be a list of invoice objects.
    Returns validation results and summary.
    """
    try:
        if not invoices:
            raise HTTPException(status_code=400, detail="No invoices provided")
        
        # Validate the batch
        result = validator.validate_batch(invoices)
        
        return JSONResponse(
            content=result,
            status_code=200
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Validation error: {str(e)}")

@app.post("/extract-and-validate-pdfs")
async def extract_and_validate_pdfs(
    files: List[UploadFile] = File(...)
):
    """
    Extract data from uploaded PDFs and validate them.
    
    Accepts multiple PDF files.
    Returns both extracted data and validation results.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
    
    # Process each file
    processed_files = []
    temp_files = []
    
    try:
        for file in files:
            # Check file type
            if not file.filename.lower().endswith('.pdf'):
                raise HTTPException(
                    status_code=400, 
                    detail=f"File {file.filename} is not a PDF"
                )
            
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
                content = await file.read()
                tmp.write(content)
                temp_path = tmp.name
                temp_files.append(temp_path)
            
            # Extract data
            extracted_data, confidence = extractor.extract_from_pdf(temp_path)
            
            if extracted_data:
                extracted_data['source_file'] = file.filename
                extracted_data['extraction_confidence'] = confidence
                processed_files.append(extracted_data)
        
        # Clean up temporary files
        for temp_file in temp_files:
            try:
                os.unlink(temp_file)
            except:
                pass
        
        # Validate extracted data
        if processed_files:
            validation_result = validator.validate_batch(processed_files)
            
            response = {
                "processing_summary": {
                    "total_files": len(files),
                    "successfully_extracted": len(processed_files),
                    "failed_extraction": len(files) - len(processed_files)
                },
                "extracted_data": processed_files,
                "validation_results": validation_result
            }
            
            return response
        else:
            raise HTTPException(status_code=400, detail="Failed to extract data from any PDF")
            
    except Exception as e:
        # Clean up on error
        for temp_file in temp_files:
            try:
                os.unlink(temp_file)
            except:
                pass
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.post("/process-folder")
async def process_folder(folder_path: str):
    """
    Process all PDFs in a folder (for local development).
    
    Note: In production, this would require proper authentication
    and security measures.
    """
    try:
        # Security check - ensure path is within allowed directory
        folder_path = os.path.abspath(folder_path)
        allowed_root = os.path.abspath(".")
        
        if not folder_path.startswith(allowed_root):
            raise HTTPException(status_code=403, detail="Access to folder denied")
        
        if not os.path.exists(folder_path):
            raise HTTPException(status_code=404, detail=f"Folder not found: {folder_path}")
        
        # Extract and validate
        invoices = extractor.extract_from_folder(folder_path)
        
        if not invoices:
            return {
                "message": "No invoices found or extracted",
                "folder": folder_path
            }
        
        result = validator.validate_batch(invoices)
        
        return {
            "folder": folder_path,
            "file_count": len([f for f in os.listdir(folder_path) if f.lower().endswith('.pdf')]),
            "results": result
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)