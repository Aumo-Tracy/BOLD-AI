# utils/logger.py
import json
import streamlit as st
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
from config.settings import LOGS_DIR

class AppLogger:
    """Centralized logging utility - boring and reliable"""
    
    def __init__(self):
        self.logs_dir = LOGS_DIR
        self.logs_dir.mkdir(exist_ok=True)
    
    def _write_log(self, filename: str, entry: Dict[str, Any]):
        """Write single JSONL entry"""
        log_file = self.logs_dir / filename
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')
    
    def _get_session_id(self) -> str:
        """Get current session ID from Streamlit state"""
        return st.session_state.get('session_id', 'unknown')
    
    def log_security_violation(self, violation_type: str, user_input: str, pattern: str):
        """Log security events"""
        self._write_log('security_violations.jsonl', {
            'timestamp': datetime.now().isoformat(),
            'type': violation_type,
            'input_preview': user_input[:200],
            'detected_pattern': pattern,
            'session_id': self._get_session_id()
        })
    
    def log_session_error(self, error_type: str, error_msg: str, context: Dict):
        """Log application errors"""
        self._write_log('session_errors.jsonl', {
            'timestamp': datetime.now().isoformat(),
            'error_type': error_type,
            'message': error_msg,
            'context': context,
            'session_id': self._get_session_id()
        })
    
    def log_prompt_test(self, prompt_id: str, score: float, details: Dict):
        """Log prompt testing results"""
        self._write_log('prompt_test_results.jsonl', {
            'timestamp': datetime.now().isoformat(),
            'prompt_id': prompt_id,
            'score': score,
            'details': details
        })
    
    def log_api_call(self, model: str, tokens_used: int, cost: float, latency: float):
        """Track API usage"""
        self._write_log('api_calls.jsonl', {
            'timestamp': datetime.now().isoformat(),
            'model': model,
            'tokens_used': tokens_used,
            'cost_usd': cost,
            'latency_seconds': latency,
            'session_id': self._get_session_id()
        })

# Global logger instance
logger = AppLogger()