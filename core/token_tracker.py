# core/token_tracker.py
from typing import Dict
from datetime import datetime

class TokenTracker:
    """
    Tracks token usage and costs across session.
    Provides warnings when approaching limits.
    """
    
    def __init__(self, warning_threshold: int = 10000):
        self.total_tokens = 0
        self.total_cost = 0.0
        self.call_history = []
        self.warning_threshold = warning_threshold
        self.warning_shown = False
    
    def add_usage(
        self,
        tokens: int,
        cost: float,
        model: str,
        timestamp: datetime = None
    ):
        """Record single API call usage"""
        self.total_tokens += tokens
        self.total_cost += cost
        
        self.call_history.append({
            'tokens': tokens,
            'cost': cost,
            'model': model,
            'timestamp': timestamp or datetime.now()
        })
    
    def should_warn(self) -> bool:
        """Check if warning threshold exceeded"""
        if self.total_tokens > self.warning_threshold and not self.warning_shown:
            self.warning_shown = True
            return True
        return False
    
    def get_stats(self) -> Dict:
        """Return current usage statistics"""
        return {
            'total_tokens': self.total_tokens,
            'total_cost': round(self.total_cost, 4),
            'calls_made': len(self.call_history),
            'avg_tokens_per_call': (
                self.total_tokens // len(self.call_history)
                if self.call_history else 0
            )
        }
    
    def reset(self):
        """Reset tracker for new session"""
        self.total_tokens = 0
        self.total_cost = 0.0
        self.call_history = []
        self.warning_shown = False


# Global instance
token_tracker = TokenTracker()