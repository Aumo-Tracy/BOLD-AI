# models/interview.py
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import List, Literal
from datetime import datetime

class InterviewQuestion(BaseModel):
    """Single interview question with validation"""
    id: int
    question: str = Field(..., min_length=10, max_length=2000)
    category: str
    expected_approach: str
    hints: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    common_pitfalls: List[str] = Field(default_factory=list)
    
    @field_validator('hints', 'assumptions', 'common_pitfalls')
    @classmethod
    def validate_non_empty_lists(cls, v):
        """Ensure list items are not empty strings"""
        if v is None:
            return []
        return [item for item in v if item and item.strip()]

class InterviewQuestionsList(BaseModel):
    """Complete JSON Format 1 - Interview Questions List"""
    session_id: str
    interview_type: Literal['coding', 'behavioral', 'system_design', 'ai_ml', 'mock_screening']
    difficulty: Literal['easy', 'medium', 'hard']
    questions: List[InterviewQuestion]
    estimated_duration: str
    prerequisites: List[str] = Field(default_factory=list)
    generated_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "session_id": "abc-123",
                "interview_type": "coding",
                "difficulty": "medium",
                "questions": [{
                    "id": 1,
                    "question": "Given an array...",
                    "category": "Arrays, Hash Tables",
                    "expected_approach": "Use hash map...",
                    "hints": ["Think about complements", "O(1) lookup"],
                    "assumptions": ["One solution exists"],
                    "common_pitfalls": ["Using same index twice"]
                }],
                "estimated_duration": "30 mins",
                "prerequisites": ["Arrays", "Hash Tables"]
            }
        }
    )