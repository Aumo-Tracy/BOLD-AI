# utils/error_handler.py
import streamlit as st
import traceback
from typing import Callable, Any
from utils.logger import logger

class ErrorHandler:
    """
    Centralized error handler for uncaught exceptions.
    Provides user-friendly messages while logging details.
    """
    
    @staticmethod
    def handle_api_error(error: Exception, context: str = ""):
        """Handle OpenAI API errors specifically"""
        error_msg = str(error)
        
        if "rate_limit" in error_msg.lower():
            st.error("⏱️ Rate limit reached. Please wait a moment and try again.")
        elif "authentication" in error_msg.lower() or "api_key" in error_msg.lower():
            st.error("🔑 API key invalid. Check your .env file.")
        elif "timeout" in error_msg.lower():
            st.error("⏰ Request timed out. Please try again.")
        else:
            st.error("❌ API error occurred. Please try again.")
        
        logger.log_session_error(
            error_type='openai_api_error',
            error_msg=error_msg,
            context={'context': context, 'traceback': traceback.format_exc()}
        )
    
    @staticmethod
    def handle_validation_error(error: Exception, data_type: str):
        """Handle Pydantic validation errors"""
        st.error(f"⚠️ Invalid {data_type} format received.")
        st.info("💡 Try clicking 'Validate & Regenerate' to fix this.")
        
        logger.log_session_error(
            error_type='validation_error',
            error_msg=str(error),
            context={'data_type': data_type}
        )
    
    @staticmethod
    def handle_unknown_error(error: Exception, context: str = ""):
        """Catch-all for unexpected errors"""
        st.error("💥 Something unexpected happened.")
        
        logger.log_session_error(
            error_type='unknown_error',
            error_msg=str(error),
            context={
                'context': context,
                'traceback': traceback.format_exc()
            }
        )
    
    @staticmethod
    def safe_execute(func: Callable, *args, **kwargs) -> Any:
        """
        Wrapper for safe function execution.
        Returns None if error occurs.
        """
        try:
            return func(*args, **kwargs)
        except Exception as e:
            ErrorHandler.handle_unknown_error(e, context=func.__name__)
            return None

# Global instance
error_handler = ErrorHandler()