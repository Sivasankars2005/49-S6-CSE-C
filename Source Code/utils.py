import os
from pypdf import PdfReader

def allowed_file(filename):
    """Check if the file has a .pdf extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'pdf'

def is_valid_pdf(filepath):
    """Validate if the file is a readable PDF and not empty."""
    if not os.path.exists(filepath):
        return False
    if os.path.getsize(filepath) == 0:
        return False
    try:
        with open(filepath, 'rb') as f:
            reader = PdfReader(f)
            _ = len(reader.pages)
        return True
    except Exception:
        return False
