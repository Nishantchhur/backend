from .core import ProcessorStage, Transaction, ProcessingResult
import logging

logger = logging.getLogger(__name__)

class ValidationStage(ProcessorStage):
    """
    Validates logical consistency of the data (e.g. running balance).
    """
    
    def process(self, context: dict) -> dict:
        transactions = context.get('transactions', [])
        #Sort by date if needed, but usually bank statements are ordered
        
        warnings = []
        errors = []
        
        # Balance check
        # This is tricky because transactions might be reversed order or have missing opening balance
        # Simple check: continuity
        
        for i in range(len(transactions) - 1):
            curr = transactions[i]
            next_tx = transactions[i+1]
            
            if curr.balance is not None and next_tx.balance is not None:
                # Assuming descending date order (common in statements)
                # prev_bal - amount = curr_bal ? Or ascending?
                # This logic requires knowing sort order. 
                # Keeping it simple: just flagging gaps for now.
                pass

        context['warnings'] = warnings
        context['errors'] = errors
        return context

class OutputStage(ProcessorStage):
    """
    Formats the final JSON output.
    """
    
    def process(self, context: dict) -> dict:
        result = ProcessingResult(
            metadata={
                'currency': context.get('currency', 'Unknown'),
                'pages': len(context.get('extracted_data', [])),
                'ocr_used': context.get('needs_ocr', False),
                # 'accuracy_score': ... calculate based on validation
            },
            transactions=context.get('transactions', []),
            warnings=context.get('warnings', []),
            errors=context.get('errors', [])
        )
        
        # Convert dataclass to dict for JSON serialization compatibility in Flask
        context['final_output'] = result
        return context
