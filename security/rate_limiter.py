# security/rate_limiter.py
from collections import deque
from datetime import datetime, timedelta
from typing import Tuple, Dict
from utils.logger import logger

class HybridRateLimiter:
    """
    Implements both time-based and token-based rate limiting.
    Time-based: Max requests per time window
    Token-based: Max tokens per session
    """
    
    def __init__(
        self,
        max_requests_per_minute: int = 20,
        max_tokens_per_session: int = 50000,
        time_window_seconds: int = 60
    ):
        self.max_requests = max_requests_per_minute
        self.max_tokens = max_tokens_per_session
        self.time_window = timedelta(seconds=time_window_seconds)
        
        # Track requests with timestamps
        self.request_times = deque()
        self.session_tokens = 0
    
    def check_rate_limit(self) -> Tuple[bool, str]:
        """
        Check if request should be allowed.
        
        Returns:
            (allowed: bool, reason: str)
        """
        now = datetime.now()
        
        # Remove old requests outside time window
        while self.request_times and now - self.request_times[0] > self.time_window:
            self.request_times.popleft()
        
        # Check time-based limit
        if len(self.request_times) >= self.max_requests:
            logger.log_security_violation(
                violation_type='rate_limit_time',
                user_input='N/A',
                pattern=f'{len(self.request_times)} requests in window'
            )
            return False, f"Rate limit: max {self.max_requests} requests per minute"
        
        # Check token-based limit
        if self.session_tokens >= self.max_tokens:
            logger.log_security_violation(
                violation_type='rate_limit_tokens',
                user_input='N/A',
                pattern=f'{self.session_tokens} tokens used'
            )
            return False, f"Token limit: max {self.max_tokens} tokens per session"
        
        return True, ""
    
    def record_request(self, tokens_used: int):
        """Record successful request"""
        self.request_times.append(datetime.now())
        self.session_tokens += tokens_used
    
    def reset(self):
        """Reset limiter for new session"""
        self.request_times.clear()
        self.session_tokens = 0
    
    def get_status(self) -> Dict:
        """Return current rate limit status"""
        now = datetime.now()
        
        # Clean old requests first
        while self.request_times and now - self.request_times[0] > self.time_window:
            self.request_times.popleft()
        
        return {
            'requests_in_window': len(self.request_times),
            'max_requests': self.max_requests,
            'tokens_used': self.session_tokens,
            'max_tokens': self.max_tokens,
            'time_until_reset': self._time_until_reset()
        }
    
    def _time_until_reset(self) -> float:
        """Seconds until oldest request expires"""
        if not self.request_times:
            return 0.0
        oldest = self.request_times[0]
        expires_at = oldest + self.time_window
        remaining = (expires_at - datetime.now()).total_seconds()
        return max(0.0, remaining)

# Global instance
rate_limiter = HybridRateLimiter()