# ui/chat/message_helpers.py
import streamlit as st

def display_typing_indicator():
    """Show typing indicator while waiting for response"""
    with st.chat_message("assistant"):
        st.write("🤔 Thinking...")

def display_error_message(error_msg: str):
    """Display error in chat"""
    with st.chat_message("assistant"):
        st.error(f"❌ {error_msg}")

def display_info_message(info_msg: str):
    """Display info in chat"""
    with st.chat_message("assistant"):
        st.info(f"ℹ️ {info_msg}")

def display_system_message(msg: str):
    """Display system message"""
    with st.chat_message("assistant"):
        st.success(msg)