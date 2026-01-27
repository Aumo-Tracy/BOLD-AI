# core/json_validator.py
"""
JSON Validator - Validates OpenAI responses against Pydantic models.
Handles malformed JSON and cleaning.
"""

import json
from typing import Optional
from pydantic import ValidationError

# Import models
from models.interview import InterviewQuestionsList
from models.feedback import FeedbackEvaluation
from models.coding import CodingBreakdown

# Import logger
from utils.logger import logger


class JSONValidator:
    """
    Validates OpenAI JSON responses against Pydantic models.
    Handles malformed JSON and provides regeneration triggers.
    """
    
    def validate_interview_questions(self, raw_response: str) -> Optional[InterviewQuestionsList]:
        """
        Validate and parse Format 1: Interview Questions List
        
        Args:
            raw_response: Raw string from OpenAI
            
        Returns:
            Parsed InterviewQuestionsList or None if validation fails
        """
        cleaned = self._clean_json_response(raw_response)
        
        try:
            data = json.loads(cleaned)
            return InterviewQuestionsList.model_validate(data)
            
        except json.JSONDecodeError as e:
            logger.log_session_error(
                error_type='json_decode_error',
                error_msg=str(e),
                context={'raw_response': raw_response[:500]}
            )
            return None
            
        except ValidationError as e:
            logger.log_session_error(
                error_type='json_validation_error',
                error_msg=str(e),
                context={'raw_response': raw_response[:500]}
            )
            return None
    
    def validate_feedback(self, raw_response: str) -> Optional[FeedbackEvaluation]:
        """
        Validate and parse Format 2: Feedback Evaluation
        
        Args:
            raw_response: Raw string from OpenAI
            
        Returns:
            Parsed FeedbackEvaluation or None if validation fails
        """
        cleaned = self._clean_json_response(raw_response)
        
        try:
            data = json.loads(cleaned)
            return FeedbackEvaluation.model_validate(data)
            
        except json.JSONDecodeError as e:
            logger.log_session_error(
                error_type='json_decode_error',
                error_msg=str(e),
                context={'raw_response': raw_response[:500]}
            )
            return None
            
        except ValidationError as e:
            logger.log_session_error(
                error_type='json_validation_error',
                error_msg=str(e),
                context={'raw_response': raw_response[:500]}
            )
            return None
    
    def validate_coding_breakdown(self, raw_response: str) -> Optional[CodingBreakdown]:
        """
        Validate and parse Format 3: Coding Interview Breakdown
        
        Args:
            raw_response: Raw string from OpenAI
            
        Returns:
            Parsed CodingBreakdown or None if validation fails
        """
        cleaned = self._clean_json_response(raw_response)
        
        try:
            data = json.loads(cleaned)
            return CodingBreakdown.model_validate(data)
            
        except json.JSONDecodeError as e:
            logger.log_session_error(
                error_type='json_decode_error',
                error_msg=str(e),
                context={'raw_response': raw_response[:500]}
            )
            return None
            
        except ValidationError as e:
            logger.log_session_error(
                error_type='json_validation_error',
                error_msg=str(e),
                context={'raw_response': raw_response[:500]}
            )
            return None
    
    def _clean_json_response(self, response: str) -> str:
        """
        Remove markdown code blocks and extra whitespace.
        
        Handles these formats:
````json {...} ```
``` {...} ```
            {...}
        
        Args:
            response: Raw response string
            
        Returns:
            Cleaned JSON string
        """
        cleaned = response.strip()
        
        # Remove markdown code fences if present
        if cleaned.startswith('```'):
            lines = cleaned.split('\n')
            
            # Remove opening fence (first line)
            if lines[0].strip().startswith('```'):
                lines = lines[1:]
            
            # Remove closing fence (last line)
            if lines and lines[-1].strip() == '```':
                lines = lines[:-1]
            
            cleaned = '\n'.join(lines)
        
        return cleaned.strip()
    
    def is_valid_json(self, text: str) -> bool:
        """
        Quick check if text is valid JSON
        
        Args:
            text: String to validate
            
        Returns:
            True if valid JSON, False otherwise
        """
        try:
            cleaned = self._clean_json_response(text)
            json.loads(cleaned)
            return True
        except (json.JSONDecodeError, ValueError):
            return False