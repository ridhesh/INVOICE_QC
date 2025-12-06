import os
import re
import json
from datetime import datetime
from typing import List, Dict, Optional, Tuple, Any

try:
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

from .config import FIELD_PATTERNS

class InvoiceExtractor:
    """Extracts structured data from invoice PDFs or text files."""
    
    def __init__(self, confidence_threshold: float = 0.7):
        self.confidence_threshold = confidence_threshold
        self.compiled_patterns = self._compile_patterns()
    
    def _compile_patterns(self) -> Dict[str, List[re.Pattern]]:
        """Compile all regex patterns for efficiency."""
        compiled = {}
        for field, patterns in FIELD_PATTERNS.items():
            compiled[field] = [re.compile(pattern, re.IGNORECASE | re.MULTILINE) 
                             for pattern in patterns]
        return compiled
    
    def extract_from_pdf(self, pdf_path: str) -> Tuple[Dict[str, Any], float]:
        """
        Extract invoice data from a PDF or text file.
        Returns (extracted_data, confidence_score)
        """
        try:
            text = ""
            
            # First try to read as text file
            try:
                with open(pdf_path, 'r', encoding='utf-8') as f:
                    text = f.read()
            except UnicodeDecodeError:
                # If it's a binary PDF, try to use pdfplumber if available
                if PDF_AVAILABLE:
                    try:
                        with pdfplumber.open(pdf_path) as pdf:
                            for page in pdf.pages:
                                page_text = page.extract_text()
                                if page_text:
                                    text += page_text + "\n"
                    except:
                        # Fallback to binary read with utf-8 decode
                        with open(pdf_path, 'rb') as f:
                            text = f.read().decode('utf-8', errors='ignore')
                else:
                    # No PDF support, try binary read
                    with open(pdf_path, 'rb') as f:
                        text = f.read().decode('utf-8', errors='ignore')
            
            if not text or len(text.strip()) < 10:
                return {}, 0.0
            
            # Extract fields using patterns
            extracted = self._extract_fields(text)
            
            # Calculate confidence
            confidence = self._calculate_confidence(extracted, text)
            
            # Add metadata
            extracted['source_file'] = os.path.basename(pdf_path)
            extracted['extraction_confidence'] = confidence
            
            return extracted, confidence
                
        except Exception as e:
            print(f"Error processing {pdf_path}: {e}")
            return {}, 0.0
    
    def _extract_fields(self, text: str) -> Dict[str, Any]:
        """Extract fields using regex patterns."""
        extracted = {}
        
        for field, patterns in self.compiled_patterns.items():
            for pattern in patterns:
                match = pattern.search(text)
                if match:
                    value = match.group(1).strip()
                    if value and value.lower() not in ['none', 'n/a', '']:
                        extracted[field] = value
                        break  # Stop after first successful match
        
        # Clean and convert amounts
        if 'gross_total' in extracted:
            try:
                amount_str = extracted['gross_total'].replace(',', '').replace('$', '').replace('€', '').replace('£', '')
                extracted['gross_total'] = float(amount_str)
                # Estimate net and tax if not present
                if 'net_total' not in extracted:
                    extracted['net_total'] = extracted['gross_total'] * 0.9
                if 'tax_amount' not in extracted:
                    extracted['tax_amount'] = extracted['gross_total'] * 0.1
            except:
                pass
        
        # Set default currency if not present
        if 'currency' not in extracted:
            extracted['currency'] = 'USD'
        
        return extracted
    
    def _calculate_confidence(self, extracted: Dict, text: str) -> float:
        """Calculate confidence score for extraction."""
        required_fields = ['invoice_number', 'invoice_date', 'seller_name', 'buyer_name', 'gross_total']
        
        found_fields = sum(1 for field in required_fields if field in extracted and extracted[field])
        field_score = found_fields / len(required_fields)
        
        # Bonus for longer text (more content)
        text_score = min(len(text) / 1000, 0.3)  # Max 0.3 bonus
        
        confidence = field_score * 0.7 + text_score * 0.3
        return round(min(confidence, 1.0), 2)
    
    def extract_from_folder(self, folder_path: str) -> List[Dict]:
        """Extract invoices from all PDFs in a folder."""
        invoices = []
        
        if not os.path.exists(folder_path):
            raise FileNotFoundError(f"Folder not found: {folder_path}")
        
        # Look for PDF and text files
        valid_extensions = ['.pdf', '.txt', '.json']
        files = [f for f in os.listdir(folder_path) 
                if any(f.lower().endswith(ext) for ext in valid_extensions)]
        
        if not files:
            print(f"Warning: No supported files found in {folder_path}")
            return invoices
        
        print(f"Found {len(files)} files to process...")
        
        for filename in files:
            file_path = os.path.join(folder_path, filename)
            print(f"Processing: {filename}")
            
            extracted_data, confidence = self.extract_from_pdf(file_path)
            
            if extracted_data and confidence >= self.confidence_threshold:
                extracted_data['source_file'] = filename
                extracted_data['extraction_confidence'] = confidence
                invoices.append(extracted_data)
                print(f"  [OK] Extracted (confidence: {confidence:.2f})")
            else:
                print(f"  ✗ Failed to extract or low confidence")
        
        return invoices