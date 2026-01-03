# Core processing components
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import logging
from dataclasses import dataclass, field
import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class Transaction:
    date: str
    description: str
    amount: float
    currency: str
    balance: Optional[float] = None
    category: Optional[str] = None
    confidence: float = 1.0
    flags: List[str] = field(default_factory=list)
    raw_data: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ProcessingResult:
    metadata: Dict[str, Any]
    transactions: List[Transaction]
    warnings: List[str]
    errors: List[str]

class ProcessorStage(ABC):
    """Abstract base class for processing stages."""
    
    @abstractmethod
    def process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the stage logic.
        
        Args:
            context: Dictionary containing state and data passed between stages.
            
        Returns:
            Updated context dictionary.
        """
        pass

class Pipeline:
    """Orchestrates the processing stages."""
    
    def __init__(self):
        self.stages: List[ProcessorStage] = []
        
    def add_stage(self, stage: ProcessorStage):
        self.stages.append(stage)
        
    def execute(self, initial_context: Dict[str, Any]) -> Dict[str, Any]:
        context = initial_context.copy()
        for stage in self.stages:
            try:
                logger.info(f"Executing stage: {stage.__class__.__name__}")
                context = stage.process(context)
            except Exception as e:
                logger.error(f"Stage {stage.__class__.__name__} failed: {e}")
                if 'errors' not in context:
                    context['errors'] = []
                context['errors'].append(f"Stage {stage.__class__.__name__} failed: {str(e)}")
                # Depending on severity, we might want to break or continue
                # For critical stages, we should probably stop.
                # Here we continue to allow partial results if possible, but real logic might differ.
        return context
