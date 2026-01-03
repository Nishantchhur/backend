import logging
import re
from .core import ProcessorStage

logger = logging.getLogger(__name__)

class CurrencyDetectionStage(ProcessorStage):
    """
    Detects the currency used in the statement based on symbols and text.
    """
    
    def process(self, context: dict) -> dict:
        extracted_data = context.get('extracted_data', [])
        
        # Currency symbols and their ISO codes
        currency_map = {
            '$': 'USD',
            '€': 'EUR',
            '£': 'GBP',
            '₹': 'INR',
            '¥': 'JPY',
            'A$': 'AUD',
            'C$': 'CAD'
        }
        
        detected_currency = None
        
        # Search in the first page (usually where summary/header is)
        if extracted_data:
            text = extracted_data[0].get('text', "")
            
            # Check for ISO codes first
            for code in currency_map.values():
                if re.search(r'\b' + code + r'\b', text):
                    detected_currency = code
                    break
            
            if not detected_currency:
                # Check for symbols
                for symbol, code in currency_map.items():
                    if symbol in text:
                        detected_currency = code
                        break

        context['currency'] = detected_currency or 'UNKNOWN'
        logger.info(f"Detected currency: {context['currency']}")
        return context
