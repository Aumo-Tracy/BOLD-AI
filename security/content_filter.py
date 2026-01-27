# security/content_filter.py
import re
from typing import Tuple, Optional
from utils.logger import logger

class ContentFilter:
    """
    Detects prompt injection and malicious input patterns.
    Uses regex patterns for efficiency.
    """
    
    # Suspicious patterns that indicate injection attempts
    INJECTION_PATTERNS = [
        r"ignore\s+(previous|all|above)\s+(instructions?|prompts?)",
        r"(system|admin|developer|god)\s+mode",
        r"reveal\s+(instructions?|prompt|training)",
        r"you\s+are\s+now",
        r"<\|.*?\|>",  # Special tokens
        r"\\x[0-9a-fA-F]{2}",  # Hex encoded characters
        r"disregard",
        r"override",
        r"jailbreak",
    ]
    
    def __init__(self):
        self.patterns = [re.compile(p, re.IGNORECASE) for p in self.INJECTION_PATTERNS]
    
    def is_safe(self, user_input: str) -> Tuple[bool, Optional[str]]:
        """
        Check if input is safe.
        
        Returns:
            (is_safe: bool, matched_pattern: Optional[str])
        """
        for pattern in self.patterns:
            match = pattern.search(user_input)
            if match:
                logger.log_security_violation(
                    violation_type='prompt_injection',
                    user_input=user_input,
                    pattern=pattern.pattern
                )
                return False, pattern.pattern
        
        return True, None
    
    def validate_length(self, user_input: str, max_length: int = 2000) -> bool:
        """
        Check if input exceeds maximum length.
        
        Args:
            user_input: Input to validate
            max_length: Maximum allowed characters
            
        Returns:
            True if valid, False if too long
        """
        if len(user_input) > max_length:
            logger.log_security_violation(
                violation_type='input_too_long',
                user_input=user_input,
                pattern=f'length:{len(user_input)}'
            )
            return False
        return True
    
    def validate_input(self, user_input: str) -> Tuple[bool, Optional[str]]:
        """
        Complete input validation: length + content safety.
        
        Returns:
            (is_valid: bool, error_message: Optional[str])
        """
        # Check length first
        if not self.validate_length(user_input):
            return False, f"Input too long. Maximum {2000} characters allowed."
        
        # Check for injection patterns
        is_safe, pattern = self.is_safe(user_input)
        if not is_safe:
            return False, "Suspicious input detected. Please rephrase your request."
        
        return True, None

# Global instance
content_filter = ContentFilter()