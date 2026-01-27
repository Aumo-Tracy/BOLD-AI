# app_chat.py - Chatbot Mode Version
import streamlit as st
from config.settings import OPENAI_API_KEY
from utils.session_manager import SessionManager
from utils.error_handler import error_handler
from core.openai_client import OpenAIClient
from core.prompt_engine import PromptEngine
from core.json_validator import JSONValidator
from core.token_tracker import token_tracker
from security.rate_limiter import rate_limiter
from models.settings import ModelConfig
from ui.chat.chat_interface import (
    render_chat_container,
    render_chat_input,
    display_interview_question_in_chat,
    display_coding_breakdown_in_chat
)
from ui.chat.message_helpers import display_error_message, display_system_message

st.set_page_config(
    page_title="Interview Practice - Chat Mode",
    page_icon="💬",
    layout="wide"
)

# Initialize session
SessionManager.initialize()

def main():
    st.title("💬 Interview Practice - Chat Mode")
    st.markdown("### Interactive AI Interview Practice")
    
    # API Key check
    if not OPENAI_API_KEY:
        st.error("⚠️ OpenAI API key not found.")
        st.stop()
    
    # Sidebar for settings and controls
    with st.sidebar:
        st.header("⚙️ Interview Settings")
        
        # Settings (locked after starting)
        if not st.session_state.conversation_started:
            interview_type = st.selectbox(
                "Interview Type",
                ['coding', 'behavioral', 'system_design', 'ai_ml', 'mock_screening'],
                key='interview_type_select'
            )
            
            difficulty = st.selectbox(
                "Difficulty",
                ['easy', 'medium', 'hard'],
                index=1,
                key='difficulty_select'
            )
            
            technique = st.selectbox(
                "Prompt Style",
                ['few_shot', 'chain_of_thought', 'role_based'],
                key='technique_select'
            )
            
            if interview_type == 'coding':
                output_format = st.radio(
                    "Format",
                    ['Standard Question', 'Detailed Breakdown'],
                    key='format_select'
                )
            else:
                output_format = 'Standard Question'
            
            st.markdown("---")
            
            # Start interview button
            if st.button("🚀 Start Interview", use_container_width=True, type="primary"):
                generate_initial_question(interview_type, difficulty, technique, output_format)
        
        else:
            # Show locked settings
            st.info("**Settings Locked**")
            st.write(f"**Type:** {st.session_state.get('locked_interview_type', 'N/A')}")
            st.write(f"**Difficulty:** {st.session_state.get('locked_difficulty', 'N/A')}")
            
            st.markdown("---")
            
            # Chat controls
            if st.button("🔄 New Interview", use_container_width=True):
                SessionManager.clear_chat()
                st.rerun()
            
            if st.button("📊 View Stats", use_container_width=True):
                show_stats_sidebar()
    
    # Main chat area
    if st.session_state.conversation_started:
        # Render chat history
        render_chat_container()
        
        # Chat input
        user_input = render_chat_input()
        
        if user_input:
            # Add user message to history
            SessionManager.add_message("user", user_input)
            
            # Display user message immediately
            with st.chat_message("user"):
                st.markdown(user_input)
            
            # Generate response
            handle_chat_message(user_input)
            st.rerun()
    
    else:
        # Welcome screen
        st.markdown("""
        ## 👋 Welcome to Interactive Interview Practice!
        
        **How it works:**
        1. Choose your interview type and difficulty in the sidebar
        2. Click "Start Interview" to begin
        3. The AI will present a question
        4. Chat naturally - ask for hints, clarifications, or provide your answer
        5. Get real-time feedback and follow-ups
        
        **Features:**
        - 💬 Natural conversation flow
        - 💡 Progressive hints on request
        - 📝 Detailed feedback on answers
        - 🔄 Follow-up questions
        - 📊 Session tracking
        
        **Ready? Configure settings in the sidebar and click Start Interview!**
        """)

def generate_initial_question(interview_type, difficulty, technique, output_format):
    """Generate the initial interview question"""
    
    # Lock settings
    st.session_state.conversation_started = True
    st.session_state.locked_interview_type = interview_type
    st.session_state.locked_difficulty = difficulty
    st.session_state.locked_technique = technique
    st.session_state.locked_output_format = output_format
    SessionManager.lock_settings()
    
    # Check rate limit
    allowed, reason = rate_limiter.check_rate_limit()
    if not allowed:
        display_error_message(reason)
        return
    
    try:
        # Initialize components
        client = OpenAIClient()
        engine = PromptEngine()
        validator = JSONValidator()
        
        # Determine format
        format_param = 'coding_breakdown' if output_format == 'Detailed Breakdown' else 'standard'
        
        # Build messages
        messages = engine.build_messages(
            interview_type=interview_type,
            technique=technique,
            difficulty=difficulty,
            output_format=format_param
        )
        
        # Get config
        config = st.session_state.get('custom_model_config', ModelConfig())
        
        # Call API
        with st.spinner("Generating your interview question..."):
            response = client.generate_completion(messages, config, enforce_json=True)
        
        if response:
            # Track usage
            rate_limiter.record_request(response['tokens_used'])
            token_tracker.add_usage(
                tokens=response['tokens_used'],
                cost=response['cost'],
                model=response['model']
            )
            
            # Validate and display
            if format_param == 'coding_breakdown':
                validated = validator.validate_coding_breakdown(response['content'])
                if validated:
                    st.session_state.current_question = validated
                    display_coding_breakdown_in_chat(validated)
            else:
                validated = validator.validate_interview_questions(response['content'])
                if validated:
                    st.session_state.current_question = validated
                    display_interview_question_in_chat(validated, validated.questions[0])
            
            if not validated:
                display_error_message("Failed to generate question. Please try again.")
    
    except Exception as e:
        display_error_message(f"Error: {str(e)}")

def handle_chat_message(user_input):
    """Handle user message and generate AI response"""
    
    # Check rate limit
    allowed, reason = rate_limiter.check_rate_limit()
    if not allowed:
        display_error_message(reason)
        return
    
    try:
        client = OpenAIClient()
        engine = PromptEngine()
        
        # Get locked settings
        interview_type = st.session_state.locked_interview_type
        difficulty = st.session_state.locked_difficulty
        technique = st.session_state.locked_technique
        output_format = st.session_state.locked_output_format
        
        format_param = 'coding_breakdown' if output_format == 'Detailed Breakdown' else 'standard'
        
        # Build chat messages with history
        messages = engine.build_chat_messages(
            interview_type=interview_type,
            technique=technique,
            difficulty=difficulty,
            user_message=user_input,
            conversation_history=st.session_state.messages[:-1],  # Exclude current message
            output_format=format_param
        )
        
        # Get config
        config = st.session_state.get('custom_model_config', ModelConfig())
        
        # Call API (no JSON mode for chat)
        with st.spinner("AI is thinking..."):
            response = client.generate_completion(messages, config, enforce_json=False)
        
        if response:
            # Track usage
            rate_limiter.record_request(response['tokens_used'])
            token_tracker.add_usage(
                tokens=response['tokens_used'],
                cost=response['cost'],
                model=response['model']
            )
            
            # Display response
            ai_response = response['content']
            
            with st.chat_message("assistant"):
                st.markdown(ai_response)
            
            # Add to history
            SessionManager.add_message("assistant", ai_response)
    
    except Exception as e:
        display_error_message(f"Error: {str(e)}")

def show_stats_sidebar():
    """Show statistics in sidebar"""
    stats = token_tracker.get_stats()
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Session Stats")
    st.sidebar.metric("Messages", len(st.session_state.messages))
    st.sidebar.metric("Tokens", f"{stats['total_tokens']:,}")
    st.sidebar.metric("Cost", f"${stats['total_cost']:.4f}")

if __name__ == "__main__":
    main()