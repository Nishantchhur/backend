from .core import Pipeline
from .ingestion import PDFIngestionStage
from .extraction import TextExtractionStage
from .ocr import OCRFallbackStage
from .currency import CurrencyDetectionStage
from .parsing import RowDetectionStage
from .normalization import NormalizationStage
from .rules import RulesEngineStage
from .validation import ValidationStage, OutputStage
from typing import Dict, Any

def create_processor_pipeline() -> Pipeline:
    """
    Factory function to assemble the production pipeline.
    """
    pipeline = Pipeline()
    
    # 1. Ingestion
    pipeline.add_stage(PDFIngestionStage())
    
    # 2. Text & Table Extraction
    pipeline.add_stage(TextExtractionStage())
    
    # 3. OCR Fallback (Conditional)
    pipeline.add_stage(OCRFallbackStage())
    
    # 4. Currency Detection
    pipeline.add_stage(CurrencyDetectionStage())
    
    # 5. Row Detection
    pipeline.add_stage(RowDetectionStage())
    
    # 6. Normalization
    pipeline.add_stage(NormalizationStage())
    
    # 7. Rules Engine
    pipeline.add_stage(RulesEngineStage())
    
    # 8. Validation & Scoring
    pipeline.add_stage(ValidationStage())
    
    # 9. Output Formatting
    pipeline.add_stage(OutputStage())
    
    return pipeline

def process_statement(input_path: str, rules: list = None) -> Dict[str, Any]:
    """
    Entry point for processing a bank statement.
    """
    pipeline = create_processor_pipeline()
    
    initial_context = {
        'input_path': input_path,
        'rules': rules or []
    }
    
    final_context = pipeline.execute(initial_context)
    
    # Extract the final result object
    result = final_context.get('final_output')
    
    if not result:
        return {
            'error': 'Pipeline failed to produce output',
            'details': final_context.get('errors', [])
        }
        
    return result
