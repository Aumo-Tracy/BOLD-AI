# ui/chat/chat_interface.py
import streamlit as st
from typing import Optional

def render_chat_container():
    """Render the main chat container with message history"""
    
    # Chat container with fixed height and scrolling
    chat_container = st.container()
    
    with chat_container:
        # Display all messages
        for message in st.session_state.messages:
            with st.chat_message(message['role']):
                st.markdown(message['content'])

def render_chat_input(
    placeholder: str = "Ask a follow-up question or request clarification...",
    disabled: bool = False
) -> Optional[str]:
    """
    Render chat input field and return user input.
    
    Args:
        placeholder: Input placeholder text
        disabled: Whether input is disabled
        
    Returns:
        User input string or None
    """
    return st.chat_input(placeholder, disabled=disabled)

def display_interview_question_in_chat(question_data, question_obj):
    """Display interview question as a chat message"""
    
    # Format the question nicely
    content = f"""**📋 Interview Question**

**Category:** {question_obj.category}
**Difficulty:** {question_data.difficulty.upper()}
**Duration:** {question_data.estimated_duration}

---

### Question:
{question_obj.question}

---

**💡 Hints Available:** {len(question_obj.hints)}
**⚠️ Common Pitfalls:** {len(question_obj.common_pitfalls)}

*Type your answer or ask for hints!*
"""
    
    # Add as assistant message
    with st.chat_message("assistant"):
        st.markdown(content)
    
    # Store in session
    from utils.session_manager import SessionManager
    SessionManager.add_message("assistant", content)

def display_coding_breakdown_in_chat(breakdown):
    """Display coding breakdown as a chat message"""
    
    content = f"""**🔧 Coding Problem: {breakdown.title}**

**Difficulty:** {breakdown.difficulty.upper()}

### Problem Statement:
{breakdown.problem_statement}

---

**Constraints:**
{chr(10).join('• ' + c for c in breakdown.constraints)}

---

**Solution Approaches Available:** {len(breakdown.solution_approaches)}
**Test Cases:** {len(breakdown.test_cases)}

*Ask me about hints, test cases, or solution approaches!*
"""
    
    # Add as assistant message
    with st.chat_message("assistant"):
        st.markdown(content)
    
    # Store in session
    from utils.session_manager import SessionManager
    SessionManager.add_message("assistant", content)