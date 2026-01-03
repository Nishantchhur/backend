from .core import ProcessorStage, Transaction
import re

class RulesEngineStage(ProcessorStage):
    """
    Applies user-defined rules to categorize or flag transactions.
    """
    
    def process(self, context: dict) -> dict:
        transactions = context.get('transactions', [])
        rules = context.get('rules', []) # List of rule dicts
        
        for tx in transactions:
            for rule in rules:
                if self._matches(tx, rule.get('conditions', {})):
                    self._apply_actions(tx, rule.get('actions', {}))
                    if rule.get('stop_on_match'):
                        break
                        
        return context

    def _matches(self, tx: Transaction, conditions: dict) -> bool:
        for key, value in conditions.items():
            if key == 'description_contains':
                if value.lower() not in tx.description.lower():
                    return False
            # Add more conditions (amount_gt, etc.)
        return True

    def _apply_actions(self, tx: Transaction, actions: dict):
        if 'set_category' in actions:
            tx.category = actions['set_category']
        if 'flag_transaction' in actions:
            tx.flags.append(actions['flag_transaction'])
