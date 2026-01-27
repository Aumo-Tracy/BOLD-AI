# models/feedback.py
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Literal
from datetime import datetime

class EvaluationScore(BaseModel):
    """Individual evaluation scores"""
    overall_score: float = Field(..., ge=0.0, le=10.0)
    technical_accuracy: int = Field(..., ge=0, le=10)
    communication_clarity: int = Field(..., ge=0, le=10)
    completeness: int = Field(..., ge=0, le=10)
    problem_solving_approach: int = Field(..., ge=0, le=10)

class FeedbackEvaluation(BaseModel):
    """Complete JSON Format 2 - Feedback Evaluation"""
    session_id: str
    question_id: str
    user_response: str
    evaluation: EvaluationScore
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    improvement_suggestions: List[str] = Field(default_factory=list)
    assumptions_addressed: List[str] = Field(default_factory=list)
    pitfalls_encountered: List[str] = Field(default_factory=list)
    follow_up_questions: List[str] = Field(default_factory=list)
    next_recommended_topic: str = ""
    generated_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "session_id": "abc-123",
                "question_id": "q-456",
                "user_response": "I would use a hash map...",
                "evaluation": {
                    "overall_score": 8.5,
                    "technical_accuracy": 9,
                    "communication_clarity": 8,
                    "completeness": 8,
                    "problem_solving_approach": 9
                },
                "strengths": ["Clear explanation", "Correct approach"],
                "weaknesses": ["Missed edge case"],
                "improvement_suggestions": ["Consider null inputs"],
                "follow_up_questions": ["What about duplicates?"]
            }
        }
    )