# config/prompts.py
from pathlib import Path
from typing import Dict
import streamlit as st

class PromptLoader:
    """
    Loads prompt templates from external files at startup.
    Boring, simple, and reliable.
    """
    
    def __init__(self):
        self.templates_dir = Path(__file__).parent / 'prompt_templates'
        self.prompts: Dict[str, str] = {}
        self._load_all_prompts()
    
    def _load_all_prompts(self):
        """Load all prompt templates into memory"""
        interview_types = ['coding', 'behavioral', 'system_design', 'ai_ml', 'mock_screening']
        techniques = ['zero_shot', 'few_shot', 'chain_of_thought', 'role_based', 'structured']
        
        for interview_type in interview_types:
            for technique in techniques:
                key = f"{interview_type}_{technique}"
                file_path = self.templates_dir / interview_type / f"{technique}.txt"
                
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        self.prompts[key] = f.read().strip()
                except FileNotFoundError:
                    # For now, only coding prompts exist
                    if interview_type == 'coding':
                        st.warning(f"Template not found: {file_path}")
                    self.prompts[key] = self._get_fallback_prompt(interview_type, technique)
    
    def _get_fallback_prompt(self, interview_type: str, technique: str) -> str:
        """Provide basic fallback if template file missing"""
        return f"""You are an expert technical interviewer for {interview_type} interviews.
Generate interview questions using {technique} technique.
Difficulty level: {{difficulty}}

Respond with valid JSON matching the InterviewQuestionsList schema.
"""
    
    def get_prompt(self, interview_type: str, technique: str) -> str:
        """Retrieve a loaded prompt template"""
        key = f"{interview_type}_{technique}"
        return self.prompts.get(key, self._get_fallback_prompt(interview_type, technique))
    
    def reload_prompts(self):
        """Reload all prompts (useful for development/testing)"""
        self.prompts.clear()
        self._load_all_prompts()

# Global instance - loaded once at startup
PROMPT_LOADER = PromptLoader()
PROMPT_TEMPLATES = PROMPT_LOADER.prompts