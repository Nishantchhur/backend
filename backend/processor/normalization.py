import logging
import re
from datetime import datetime
from .core import ProcessorStage, Transaction

logger = logging.getLogger(__name__)

class NormalizationStage(ProcessorStage):
    """
    Standardizes transaction data types and formats.
    """
    
    def process(self, context: dict) -> dict:
        raw_txs = context.get('raw_transactions', [])
        normalized_txs = []
        
        currency = context.get('currency', 'USD') # Default or detected
        
        for raw in raw_txs:
            try:
                norm_tx = Transaction(
                    date=self._parse_date(raw.get('date')),
                    description=self._clean_desc(raw.get('description')),
                    amount=self._parse_amount(raw.get('amount')),
                    currency=currency,
                    balance=self._parse_amount(raw.get('balance')) if raw.get('balance') else None,
                    raw_data=raw
                )
                normalized_txs.append(norm_tx)
            except ValueError as e:
                logger.warning(f"Failed to normalize row {raw}: {e}")
                # We might want to add to a 'malformed' list instead of dropping completely
                
        context['transactions'] = normalized_txs
        return context

    def _parse_date(self, date_str: str) -> str:
        # Try common formats
        if not date_str:
            raise ValueError("Empty date")
            
        formats = [
            "%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y", "%d/%m/%Y", 
            "%d %b %Y", "%d %b %y"
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(str(date_str).strip(), fmt)
                return dt.strftime("%Y-%m-%d")
            except ValueError:
                continue
        
        # Fallback using dateutil or regex could happen here
        # Return as is if we can't strict parse, but flagging it would be better
        return str(date_str) 

    def _clean_desc(self, desc: str) -> str:
        if not desc: return ""
        return " ".join(str(desc).split())

    def _parse_amount(self, amount_str: str) -> float:
        if not amount_str:
            return 0.0
        # Remove currency symbols, commas
        clean = re.sub(r'[^\d\.\-]', '', str(amount_str))
        try:
            return float(clean)
        except ValueError:
            return 0.0
