"""Invoice Quality Control System."""
__version__ = "1.0.0"

# Import the main components
try:
    from .schemas import Invoice, LineItem
    from .extractor import InvoiceExtractor
    from .validator import InvoiceValidator
    from .config import FIELD_PATTERNS, VALIDATION_RULES
except ImportError as e:
    print(f"Warning: Could not import all modules: {e}")
    # Define placeholders
    Invoice = None
    LineItem = None
    InvoiceExtractor = None
    InvoiceValidator = None
    FIELD_PATTERNS = {}
    VALIDATION_RULES = {}

__all__ = [
    'Invoice',
    'LineItem',
    'InvoiceExtractor',
    'InvoiceValidator',
    'FIELD_PATTERNS',
    'VALIDATION_RULES'
]