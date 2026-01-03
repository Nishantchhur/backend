import logging
import re
from .core import ProcessorStage, Transaction

logger = logging.getLogger(__name__)

class RowDetectionStage(ProcessorStage):
    """
    Heuristic-based row detection from extracted text/tables.
    """
    
    def process(self, context: dict) -> dict:
        extracted_data = context.get('extracted_data', [])
        transactions = []
        
        # Regex for common date formats in bank statements
        date_pattern = re.compile(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{1,2}-\d{1,2}')
        
        for page in extracted_data:
            # Strategy 1: Use detected tables if available and they look like transaction tables
            if page.get('tables'):
                for table in page['tables']:
                    # Normalize table rows (remove None, strip whitespace)
                    clean_table = [[(cell or "").strip() for cell in row] for row in table]
                    
                    # Identify header row (dumb heuristic: row with 'Date', 'Description', etc.)
                    header_idx = self._find_header_row(clean_table)
                    
                    if header_idx is not None:
                        # Process rows after header
                        for row in clean_table[header_idx+1:]:
                            tx = self._parse_row(row)
                            if tx:
                                transactions.append(tx)
            
            # Strategy 2: Text-based line analysis (fallback)
            # This is complex to implement generically without OCR/layout analysis tools 
            # effectively reconstructing the table. 
            # For this MVP, we rely mostly on pdfplumber's table extraction or simple regex line matching.
            if not page.get('tables'):
                 lines = (page['text'] or "").split('\n')
                 for line in lines:
                     match = date_pattern.search(line)
                     if match:
                         # Potential transaction line
                         # Very naive parsing assuming Date Description Amount
                         parts = line.split()
                         if len(parts) >= 3:
                             # This is highly unreliable without coordinate analysis
                             # Just a placeholder for the logic
                             pass

        context['raw_transactions'] = transactions
        return context

    def _find_header_row(self, table: list) -> int | None:
        keywords = {'date', 'description', 'details', 'particulars', 'debit', 'credit', 'amount', 'balance'}
        for i, row in enumerate(table):
            row_set = set(str(c).lower() for c in row)
            if len(row_set.intersection(keywords)) >= 2:
                return i
        return None

    def _parse_row(self, row: list) -> dict | None:
        # A very basic row parser. In production this needs mapped column indices
        # determined from the header analysis.
        
        # Filtering out empty rows
        if not any(row): 
            return None
            
        # Heuristic: Find date, find numbers
        # If we have a date and at least one number, it's a candidate
        
        # This implementation is a stub. Real implementation needs dynamic mapping.
        # Assuming a common format: Date, Desc, ..., Amount, Balance
        try:
            # Mock extraction
            return {
                'date': row[0],
                'description': " ".join(row[1:-2]), # Middle columns
                'amount': row[-2], # Second to last usually amount/debit/credit
                'balance': row[-1]
            }
        except IndexError:
            return None
