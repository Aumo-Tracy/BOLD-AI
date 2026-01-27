# core/prompt_engine.py
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path
import uuid

class PromptEngine:
    """
    Manages prompt selection, formatting, and template rendering.
    Implements the boring, repeatable prompt system.
    """
    
    def __init__(self):
        self.templates_dir = Path(__file__).parent.parent / 'config' / 'prompt_templates'
    
    def get_system_prompt(
        self,
        interview_type: str,
        technique: str,
        difficulty: str,
        output_format: str = 'standard'
    ) -> str:
        """
        Retrieve and format system prompt.
        
        Args:
            interview_type: 'coding', 'behavioral', etc.
            technique: 'zero_shot', 'few_shot', etc.
            difficulty: 'easy', 'medium', 'hard'
            output_format: 'standard', 'coding_breakdown', 'feedback'
            
        Returns:
            Formatted system prompt string
        """
        # Determine which prompt to load
        if output_format == 'coding_breakdown':
            prompt_folder = 'coding_breakdown'
        elif output_format == 'feedback':
            prompt_folder = 'feedback'
        else:
            prompt_folder = interview_type
        
        # Load the prompt
        prompt_file = self.templates_dir / prompt_folder / f'{technique}.txt'
        
        try:
            with open(prompt_file, 'r', encoding='utf-8') as f:
                template = f.read().strip()
        except FileNotFoundError:
            # Fallback to basic prompt
            template = f"Generate a {{difficulty}} level {prompt_folder.replace('_', ' ')} output in valid JSON format."
        
        # Format with difficulty
        formatted = template.format(difficulty=difficulty)
        
        return formatted
    
    def build_messages(
        self,
        interview_type: str,
        technique: str,
        difficulty: str,
        user_message: Optional[str] = None,
        conversation_history: Optional[List[Dict]] = None,
        output_format: str = 'standard'
    ) -> List[Dict[str, str]]:
        """
        Build complete message array for OpenAI API.
        
        Args:
            interview_type: Type of interview
            technique: Prompt technique to use
            difficulty: Difficulty level
            user_message: Current user input (for chatbot mode)
            conversation_history: Previous messages (for multi-turn)
            output_format: Output format type
            
        Returns:
            List of message dicts with role and content
        """
        # Get system prompt with format
        system_prompt = self.get_system_prompt(interview_type, technique, difficulty, output_format)
        
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        # Add conversation history if exists (Phase 4 - chatbot)
        if conversation_history:
            messages.extend(conversation_history)
        
        # Add user message if provided, otherwise use default generation request
        if user_message:
            messages.append({"role": "user", "content": user_message})
        else:
            # Default: request interview question generation
            if output_format == 'coding_breakdown':
                default_msg = f"Generate a {difficulty} level coding problem breakdown with test cases and multiple solution approaches."
            else:
                default_msg = f"Generate a {difficulty} level {interview_type} interview question."
            messages.append({"role": "user", "content": default_msg})
        
        return messages
    
    def inject_json_instructions(self, base_prompt: str) -> str:
        """
        Add JSON output format instructions to prompt.
        
        This is already included in our templates, but this method
        exists for future flexibility.
        """
        json_instruction = "\n\nRespond ONLY with valid JSON. No markdown code blocks, no additional text."
        return base_prompt + json_instruction
    
    def generate_session_id(self) -> str:
        """Generate unique session ID for tracking"""
        return str(uuid.uuid4())
    
    def get_current_timestamp(self) -> str:
        """Get ISO formatted timestamp"""
        return datetime.now().isoformat()
    
    def build_chat_messages(
        self,
        interview_type: str,
        technique: str,
        difficulty: str,
        user_message: str,
        conversation_history: list,
        output_format: str = 'standard'
    ) -> List[Dict[str, str]]:
        """
        Build messages for chat mode with conversation history.
        
        Args:
            interview_type: Type of interview
            technique: Prompt technique
            difficulty: Difficulty level
            user_message: Current user input
            conversation_history: List of previous messages
            output_format: Output format type
            
        Returns:
            Complete message array for API
        """
        # Get system prompt
        system_prompt = self.get_system_prompt(interview_type, technique, difficulty, output_format)
        
        # Add chat-specific instructions
        chat_instructions = """

You are conducting an interactive interview. The candidate can:
- Ask for hints
- Request clarification
- Provide answers
- Ask follow-up questions

Respond naturally and helpfully. If they ask for hints, provide them progressively.
If they provide an answer, give constructive feedback.
"""
        
        system_prompt += chat_instructions
        
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        # Add conversation history (last 10 messages to manage context)
        recent_history = conversation_history[-10:] if len(conversation_history) > 10 else conversation_history
        
        for msg in recent_history:
            messages.append({
                "role": msg['role'],
                "content": msg['content']
            })
        
        # Add current user message
        messages.append({"role": "user", "content": user_message})
        
        return messages