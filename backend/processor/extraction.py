import pdfplumber
import logging
from .core import ProcessorStage

logger = logging.getLogger(__name__)

class TextExtractionStage(ProcessorStage):
    """
    Extracts text and tables from PDF.
    Attempts to preserve layout structure for row detection.
    """
    
    def process(self, context: dict) -> dict:
        file_path = context.get('file_path')
        pages_text = []
        tables_found = 0
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for i, page in enumerate(pdf.pages):
                    text = page.extract_text(x_tolerance=2, y_tolerance=2)
                    tables = page.extract_tables()
                    
                    page_data = {
                        'page_num': i + 1,
                        'text': text,
                        'tables': tables,
                        'width': page.width,
                        'height': page.height
                    }
                    pages_text.append(page_data)
                    if tables:
                        tables_found += len(tables)
                        
            context['extracted_data'] = pages_text
            context['extraction_metadata'] = {
                'pages_processed': len(pages_text),
                'tables_detected': tables_found,
                'text_based': True # Flag to indicate if we got text directly
            }
            
            # Simple heuristic for OCR trigger: if very little text found
            total_text_len = sum(len(p['text'] or "") for p in pages_text)
            if total_text_len < 100: # Configurable threshold
                 logger.warning("Low text density detected. OCR might be needed.")
                 context['needs_ocr'] = True
            else:
                 context['needs_ocr'] = False
                 
        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            raise
            
        return context
