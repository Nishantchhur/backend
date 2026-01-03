import logging
from .core import ProcessorStage
import pytesseract
from PIL import Image
import pdfplumber
import io

logger = logging.getLogger(__name__)

class OCRFallbackStage(ProcessorStage):
    """
    Triggers OCR if text extraction was unsuccessful or insufficient.
    Uses Tesseract via pytesseract.
    """
    
    def process(self, context: dict) -> dict:
        if not context.get('needs_ocr', False):
            logger.info("OCR not requested based on previous stages.")
            return context

        file_path = context.get('file_path')
        logger.info("Starting OCR fallback processing...")
        
        ocr_data = []
        try:
            with pdfplumber.open(file_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    # Convert PDF page to image
                    # Note: pdfplumber has a .to_image() method
                    im = page.to_image(resolution=300)
                    # Get the PIL image
                    pil_im = im.original
                    
                    # Run OCR
                    text = pytesseract.image_to_string(pil_im)
                    
                    ocr_page_data = {
                        'page_num': i + 1,
                        'text': text,
                        'method': 'OCR'
                    }
                    ocr_data.append(ocr_page_data)
            
            # Merge or replace extracted data
            # Here we append to extracted_data so both sources are available
            if 'extracted_data' not in context:
                context['extracted_data'] = []
            
            # For simplicity, if we used OCR, we might want to flag that this page's text came from OCR
            # In a more advanced version, we'd merge smartly.
            context['extracted_data_ocr'] = ocr_data
            context['extraction_metadata']['ocr_used'] = True
            
        except Exception as e:
            logger.error(f"OCR stage failed: {e}")
            # OCR is a fallback, so we might just log and continue if some text was already found
            if 'warnings' not in context: context['warnings'] = []
            context['warnings'].append(f"OCR fallback failed: {str(e)}")
            
        return context
