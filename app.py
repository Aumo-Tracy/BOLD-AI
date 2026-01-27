# app.py - Complete Merged Version with Chat Mode
import streamlit as st
from config.settings import OPENAI_API_KEY
from utils.session_manager import SessionManager
from utils.error_handler import error_handler
from core.openai_client import OpenAIClient
from core.prompt_engine import PromptEngine
from core.json_validator import JSONValidator
from core.token_tracker import token_tracker
from security.content_filter import content_filter
from security.rate_limiter import rate_limiter
from models.settings import ModelConfig, UserSettings

st.set_page_config(
    page_title="Interview Practice App",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session
SessionManager.initialize()

# ============================================================================
# DISPLAY FUNCTIONS
# ============================================================================

def display_standard_question(validated):
    """Display standard interview question format"""
    st.markdown("---")
    st.subheader("📋 Interview Question")
    
    question = validated.questions[0]
    
    st.markdown(f"**Category:** {question.category}")
    st.markdown(f"**Difficulty:** {validated.difficulty.upper()}")
    st.markdown(f"**Duration:** {validated.estimated_duration}")
    
    st.markdown("### Question")
    st.info(question.question)
    
    with st.expander("💡 Hints", expanded=False):
        for i, hint in enumerate(question.hints, 1):
            st.write(f"{i}. {hint}")
    
    with st.expander("✅ Expected Approach", expanded=False):
        st.write(question.expected_approach)
    
    with st.expander("📌 Assumptions", expanded=False):
        for assumption in question.assumptions:
            st.write(f"• {assumption}")
    
    with st.expander("⚠️ Common Pitfalls", expanded=False):
        for pitfall in question.common_pitfalls:
            st.write(f"• {pitfall}")
    
    if validated.prerequisites:
        st.markdown(f"**Prerequisites:** {', '.join(validated.prerequisites)}")


def display_coding_breakdown(breakdown):
    """Display detailed coding breakdown format"""
    st.markdown("---")
    st.subheader("🔧 Coding Problem Breakdown")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Problem", breakdown.title)
    with col2:
        st.metric("Difficulty", breakdown.difficulty.upper())
    with col3:
        st.metric("Companies", len(breakdown.companies))
    
    st.markdown("### 📝 Problem Statement")
    st.info(breakdown.problem_statement)
    
    with st.expander("📏 Constraints", expanded=True):
        for constraint in breakdown.constraints:
            st.write(f"• {constraint}")
    
    with st.expander("💡 Examples", expanded=True):
        for i, example in enumerate(breakdown.examples, 1):
            st.markdown(f"**Example {i}:**")
            st.code(f"Input: {example['input']}\nOutput: {example['output']}", language="python")
            if 'explanation' in example:
                st.write(f"*{example['explanation']}*")
            st.markdown("---")
    
    with st.expander("🧪 Test Cases", expanded=False):
        for i, test in enumerate(breakdown.test_cases, 1):
            st.markdown(f"**Test {i}** ({test.type}):")
            st.code(f"Input: {test.input}\nExpected: {test.expected_output}", language="python")
    
    st.markdown("### 🎯 Solution Approaches")
    for i, solution in enumerate(breakdown.solution_approaches, 1):
        optimal_badge = " 🌟 **OPTIMAL**" if solution.optimal else ""
        with st.expander(f"Approach {i}: {solution.approach}{optimal_badge}", expanded=solution.optimal):
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Time Complexity", solution.time_complexity)
            with col2:
                st.metric("Space Complexity", solution.space_complexity)
            
            st.markdown("**Explanation:**")
            st.write(solution.explanation)
            
            if solution.code_skeleton:
                st.markdown("**Code Skeleton:**")
                st.code(solution.code_skeleton, language="python")
    
    with st.expander("💭 Hints", expanded=False):
        for i, hint in enumerate(breakdown.hints, 1):
            st.write(f"{i}. {hint}")
    
    with st.expander("⚠️ Common Pitfalls", expanded=False):
        for pitfall in breakdown.common_pitfalls:
            st.write(f"• {pitfall}")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Related Topics:**")
        st.write(", ".join(breakdown.related_topics))
    with col2:
        st.markdown("**Asked By:**")
        st.write(", ".join(breakdown.companies))
    
    if breakdown.follow_up_variations:
        with st.expander("🔄 Follow-up Variations", expanded=False):
            for variation in breakdown.follow_up_variations:
                st.write(f"• {variation}")


# ============================================================================
# CHAT MODE FUNCTIONS
# ============================================================================

def run_chat_mode():
    """Run the interactive chat mode"""
    st.markdown("### 💬 Interactive Interview Practice")
    
    # Sidebar for settings
    with st.sidebar:
        st.header("⚙️ Interview Settings")
        
        if not st.session_state.conversation_started:
            interview_type = st.selectbox(
                "Interview Type",
                ['coding', 'behavioral', 'system_design', 'ai_ml', 'mock_screening'],
                key='chat_interview_type'
            )
            
            difficulty = st.selectbox(
                "Difficulty",
                ['easy', 'medium', 'hard'],
                index=1,
                key='chat_difficulty'
            )
            
            technique = st.selectbox(
                "Prompt Style",
                ['few_shot', 'chain_of_thought', 'role_based'],
                key='chat_technique'
            )
            
            if interview_type == 'coding':
                output_format = st.radio(
                    "Format",
                    ['Standard Question', 'Detailed Breakdown'],
                    key='chat_format'
                )
            else:
                output_format = 'Standard Question'
            
            st.markdown("---")
            
            if st.button("🚀 Start Interview", use_container_width=True, type="primary"):
                st.session_state.locked_interview_type = interview_type
                st.session_state.locked_difficulty = difficulty
                st.session_state.locked_technique = technique
                st.session_state.locked_output_format = output_format
                generate_initial_question(interview_type, difficulty, technique, output_format)
                st.rerun()
        
        else:
            st.info("**Settings Locked**")
            st.write(f"**Type:** {st.session_state.get('locked_interview_type', 'N/A')}")
            st.write(f"**Difficulty:** {st.session_state.get('locked_difficulty', 'N/A')}")
            
            st.markdown("---")
            
            if st.button("🔄 New Interview", use_container_width=True):
                SessionManager.clear_chat()
                st.rerun()
            
            # Stats
            stats = token_tracker.get_stats()
            st.markdown("### 📊 Session Stats")
            st.metric("Messages", len(st.session_state.messages))
            st.metric("Tokens", f"{stats['total_tokens']:,}")
            st.metric("Cost", f"${stats['total_cost']:.4f}")
    
    # Main chat area
    if st.session_state.conversation_started:
        # Display chat history
        for message in st.session_state.messages:
            with st.chat_message(message['role']):
                st.markdown(message['content'])
        
        # Chat input
        user_input = st.chat_input("Ask a follow-up question or provide your answer...")
        
        if user_input:
            # Display user message
            with st.chat_message("user"):
                st.markdown(user_input)
            
            # Add to history
            SessionManager.add_message("user", user_input)
            
            # Generate AI response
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
        
        **👈 Configure settings in the sidebar and click Start Interview!**
        """)


def generate_initial_question(interview_type, difficulty, technique, output_format):
    """Generate the initial interview question for chat mode"""
    
    SessionManager.lock_settings()
    
    # Check rate limit
    allowed, reason = rate_limiter.check_rate_limit()
    if not allowed:
        with st.chat_message("assistant"):
            st.error(f"🚫 {reason}")
        return
    
    try:
        client = OpenAIClient()
        engine = PromptEngine()
        validator = JSONValidator()
        
        format_param = 'coding_breakdown' if output_format == 'Detailed Breakdown' else 'standard'
        
        messages = engine.build_messages(
            interview_type=interview_type,
            technique=technique,
            difficulty=difficulty,
            output_format=format_param
        )
        
        config = st.session_state.get('custom_model_config', ModelConfig())
        
        with st.spinner("Generating your interview question..."):
            response = client.generate_completion(messages, config, enforce_json=True)
        
        if response:
            rate_limiter.record_request(response['tokens_used'])
            token_tracker.add_usage(
                tokens=response['tokens_used'],
                cost=response['cost'],
                model=response['model']
            )
            
            # Validate
            if format_param == 'coding_breakdown':
                validated = validator.validate_coding_breakdown(response['content'])
            else:
                validated = validator.validate_interview_questions(response['content'])
            
            if validated:
                st.session_state.current_question = validated
                
                # Format question for chat
                if format_param == 'coding_breakdown':
                    content = format_breakdown_for_chat(validated)
                else:
                    content = format_question_for_chat(validated, validated.questions[0])
                
                # Display and save
                with st.chat_message("assistant"):
                    st.markdown(content)
                
                SessionManager.add_message("assistant", content)
            else:
                with st.chat_message("assistant"):
                    st.error("Failed to generate question. Please try again.")
    
    except Exception as e:
        with st.chat_message("assistant"):
            st.error(f"Error: {str(e)}")


def format_question_for_chat(question_data, question_obj):
    """Format standard question for chat display"""
    return f"""**📋 Interview Question**

**Category:** {question_obj.category}
**Difficulty:** {question_data.difficulty.upper()}
**Duration:** {question_data.estimated_duration}

---

### Question:
{question_obj.question}

---

**💡 Hints Available:** {len(question_obj.hints)}
**⚠️ Common Pitfalls:** {len(question_obj.common_pitfalls)}

*You can ask for hints, clarification, or provide your answer!*
"""


def format_breakdown_for_chat(breakdown):
    """Format coding breakdown for chat display"""
    return f"""**🔧 Coding Problem: {breakdown.title}**

**Difficulty:** {breakdown.difficulty.upper()}

### Problem Statement:
{breakdown.problem_statement}

---

**Constraints:**
{chr(10).join('• ' + c for c in breakdown.constraints[:3])}

---

**Solution Approaches Available:** {len(breakdown.solution_approaches)}
**Test Cases:** {len(breakdown.test_cases)}

*Ask me about hints, test cases, or solution approaches!*
"""


def handle_chat_message(user_input):
    """Handle user message in chat mode"""
    
    allowed, reason = rate_limiter.check_rate_limit()
    if not allowed:
        with st.chat_message("assistant"):
            st.error(f"🚫 {reason}")
        return
    
    try:
        client = OpenAIClient()
        engine = PromptEngine()
        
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
            conversation_history=st.session_state.messages[:-1],
            output_format=format_param
        )
        
        config = st.session_state.get('custom_model_config', ModelConfig())
        
        with st.spinner("🤔 AI is thinking..."):
            response = client.generate_completion(messages, config, enforce_json=False)
        
        if response:
            rate_limiter.record_request(response['tokens_used'])
            token_tracker.add_usage(
                tokens=response['tokens_used'],
                cost=response['cost'],
                model=response['model']
            )
            
            ai_response = response['content']
            
            with st.chat_message("assistant"):
                st.markdown(ai_response)
            
            SessionManager.add_message("assistant", ai_response)
    
    except Exception as e:
        with st.chat_message("assistant"):
            st.error(f"Error: {str(e)}")


# ============================================================================
# GENERATOR MODE FUNCTIONS
# ============================================================================

def run_generator_mode():
    """Run the question generator mode"""
    
    # Settings Panel
    st.subheader("⚙️ Configuration")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        interview_type = st.selectbox(
            "Interview Type",
            ['coding', 'behavioral', 'system_design', 'ai_ml', 'mock_screening'],
            index=0,
            key='gen_interview_type'
        )
    
    with col2:
        difficulty = st.selectbox(
            "Difficulty",
            ['easy', 'medium', 'hard'],
            index=1,
            key='gen_difficulty'
        )
    
    with col3:
        technique = st.selectbox(
            "Prompt Technique",
            ['zero_shot', 'few_shot', 'chain_of_thought', 'role_based', 'structured'],
            index=1,
            key='gen_technique'
        )
    
    if interview_type == 'coding':
        st.markdown("**Output Format:**")
        output_format = st.radio(
            "Select output format:",
            ['Standard Question', 'Detailed Breakdown with Test Cases'],
            horizontal=True,
            key='gen_format'
        )
    else:
        output_format = 'Standard Question'
    
    # Advanced Settings
    with st.expander("🎛️ Advanced OpenAI Settings", expanded=False):
        st.markdown("**Model Configuration**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            model = st.selectbox(
                "Model",
                ['gpt-4o', 'gpt-4o-mini', 'gpt-4-turbo'],
                index=1,
                help="GPT-4o: Most capable | GPT-4o-mini: Fastest & cheapest | GPT-4-turbo: Balanced"
            )
            
            temperature = st.slider(
                "Temperature",
                min_value=0.0,
                max_value=2.0,
                value=0.7,
                step=0.1,
                help="Controls randomness"
            )
            
            top_p = st.slider(
                "Top-p",
                min_value=0.0,
                max_value=1.0,
                value=0.9,
                step=0.05
            )
        
        with col2:
            max_tokens = st.slider(
                "Max Tokens",
                min_value=100,
                max_value=4000,
                value=2000,
                step=100
            )
            
            frequency_penalty = st.slider(
                "Frequency Penalty",
                min_value=-2.0,
                max_value=2.0,
                value=0.0,
                step=0.1
            )
        
        st.session_state.custom_model_config = ModelConfig(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            top_p=top_p,
            frequency_penalty=frequency_penalty
        )
    
    st.markdown("---")
    
    # Generate Button
    st.subheader("🎲 Generate Interview Question")
    
    if st.button("✨ Generate Question", use_container_width=True, type="primary"):
        
        allowed, reason = rate_limiter.check_rate_limit()
        if not allowed:
            st.error(f"🚫 {reason}")
            status = rate_limiter.get_status()
            st.info(f"⏱️ Requests: {status['requests_in_window']}/{status['max_requests']}")
            st.stop()
        
        with st.spinner(f"Generating {difficulty} {interview_type} question..."):
            try:
                client = OpenAIClient()
                engine = PromptEngine()
                validator = JSONValidator()
                
                format_param = 'coding_breakdown' if output_format == 'Detailed Breakdown with Test Cases' else 'standard'
                
                messages = engine.build_messages(
                    interview_type=interview_type,
                    technique=technique,
                    difficulty=difficulty,
                    output_format=format_param
                )
                
                config = st.session_state.get('custom_model_config', ModelConfig())
                
                response = client.generate_completion(messages, config, enforce_json=True)
                
                if response:
                    rate_limiter.record_request(response['tokens_used'])
                    token_tracker.add_usage(
                        tokens=response['tokens_used'],
                        cost=response['cost'],
                        model=response['model']
                    )
                    
                    if token_tracker.should_warn():
                        st.warning(f"⚠️ High token usage: {token_tracker.total_tokens} tokens")
                    
                    # Validate
                    if output_format == 'Detailed Breakdown with Test Cases':
                        validated = validator.validate_coding_breakdown(response['content'])
                        format_type = 'coding_breakdown'
                    else:
                        validated = validator.validate_interview_questions(response['content'])
                        format_type = 'standard'
                    
                    if validated:
                        st.success("✅ Question Generated Successfully!")
                        
                        if format_type == 'coding_breakdown':
                            display_coding_breakdown(validated)
                        else:
                            display_standard_question(validated)
                        
                        # Stats
                        st.markdown("---")
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Tokens", response['tokens_used'])
                        with col2:
                            st.metric("Cost", f"${response['cost']:.6f}")
                        with col3:
                            st.metric("Latency", f"{response['latency']:.2f}s")
                        with col4:
                            st.metric("Model", response['model'])
                        
                        st.session_state.last_json_output = validated
                    
                    else:
                        st.error("❌ JSON validation failed")
                        with st.expander("🔍 Debug Info"):
                            st.code(response['content'][:500])
                        st.session_state.json_validation_failed = True
            
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                with st.expander("🔍 Error Details"):
                    import traceback
                    st.code(traceback.format_exc())
    
    # Regenerate button
    if st.session_state.get('json_validation_failed', False):
        st.markdown("---")
        if st.button("🔄 Validate & Regenerate", use_container_width=True):
            st.session_state.json_validation_failed = False
            st.rerun()
    
    # Session Dashboard
    st.markdown("---")
    st.subheader("📊 Session Dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    
    stats = token_tracker.get_stats()
    rate_status = rate_limiter.get_status()
    
    with col1:
        st.metric("Total Tokens", f"{stats['total_tokens']:,}")
    with col2:
        st.metric("Total Cost", f"${stats['total_cost']:.4f}")
    with col3:
        st.metric("Requests", f"{rate_status['requests_in_window']}/{rate_status['max_requests']}")
    with col4:
        st.metric("Token Budget", f"{rate_status['tokens_used']:,}/{rate_status['max_tokens']:,}")
    
    # Loaded Prompts
    with st.expander("📝 Loaded Prompts (25 Total)", expanded=False):
        from config.prompts import PROMPT_LOADER
        
        total_prompts = len(PROMPT_LOADER.prompts)
        st.metric("Total Prompts", total_prompts, delta="Target: 25")
        
        if total_prompts == 25:
            st.success("✅ All prompts loaded!")
        else:
            st.warning(f"⚠️ Expected 25, found {total_prompts}")


# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    st.title("🎯 Interview Practice App")
    st.markdown("### AI-Powered Interview Preparation")
    
    # API Key check
    if not OPENAI_API_KEY:
        st.error("⚠️ OpenAI API key not found. Please add it to your .env file.")
        st.stop()
    
    st.success("✅ OpenAI API key configured")
    
    # Mode selector
    st.markdown("---")
    app_mode = st.radio(
        "**Select Mode:**",
        ['📝 Question Generator', '💬 Chat Practice'],
        horizontal=True,
        help="Generator: One-shot questions | Chat: Interactive conversation"
    )
    
    st.markdown("---")
    
    if app_mode == '💬 Chat Practice':
        run_chat_mode()
    else:
        run_generator_mode()


if __name__ == "__main__":
    main()