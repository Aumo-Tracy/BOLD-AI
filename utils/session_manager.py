# utils/session_manager.py
import streamlit as st
import uuid
from datetime import datetime
from models.settings import UserSettings, ModelConfig
from typing import Any, Dict

class SessionManager:
    """
    Manages Streamlit session state with clean initialization
    and reset logic. Boring and reliable.
    """
    
    @staticmethod
    def initialize():
        """Initialize all session state variables if not present"""
        defaults = {
            'session_id': str(uuid.uuid4()),
            'messages': [],  # Chat history: [{"role": "user/assistant", "content": "..."}]
            'settings_locked': False,
            'user_settings': UserSettings(),
            'total_tokens': 0,
            'total_cost': 0.0,
            'conversation_started': False,
            'last_json_output': None,
            'json_validation_failed': False,
            'session_start_time': datetime.now(),
            'chat_mode': False,  # NEW: Track if in chat mode
            'current_question': None,  # NEW: Store current interview question
        }
        
        for key, value in defaults.items():
            if key not in st.session_state:
                st.session_state[key] = value
    
    @staticmethod
    def reset_session():
        """
        Reset session state for new conversation.
        Preserves API key and user preferences.
        """
        keys_to_preserve = {'api_key', 'user_preferences'}
        keys_to_clear = [
            k for k in st.session_state.keys() 
            if k not in keys_to_preserve
        ]
        
        for key in keys_to_clear:
            del st.session_state[key]
        
        # Reinitialize
        SessionManager.initialize()
    
    @staticmethod
    def lock_settings():
        """Lock settings after first message"""
        st.session_state.settings_locked = True
        st.session_state.conversation_started = True
    
    @staticmethod
    def add_message(role: str, content: str):
        """Add message to chat history"""
        st.session_state.messages.append({
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat()
        })
    
    @staticmethod
    def get_chat_history(max_messages: int = 10) -> list:
        """Get recent chat history for context"""
        return st.session_state.messages[-max_messages:]
    
    @staticmethod
    def clear_chat():
        """Clear chat history but keep settings"""
        st.session_state.messages = []
        st.session_state.conversation_started = False
        st.session_state.chat_mode = False
        st.session_state.current_question = None
    
    @staticmethod
    def get_session_context() -> Dict[str, Any]:
        """Get current session context for logging/debugging"""
        return {
            'session_id': st.session_state.get('session_id'),
            'interview_type': st.session_state.user_settings.interview_type,
            'messages_count': len(st.session_state.get('messages', [])),
            'tokens_used': st.session_state.get('total_tokens', 0),
            'settings_locked': st.session_state.get('settings_locked', False),
            'chat_mode': st.session_state.get('chat_mode', False)
        }