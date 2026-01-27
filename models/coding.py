# models/coding.py
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import List, Optional, Dict, Any, Union
from datetime import datetime

class TestCase(BaseModel):
    """Single test case for coding problem"""
    input: str
    expected_output: Union[str, int, float, List, Dict]  # Flexible output type
    type: str = 'basic'  # Accept any string, not just literals
    
    model_config = ConfigDict(extra='allow')  # Allow extra fields

class SolutionApproach(BaseModel):
    """Solution approach with complexity analysis"""
    approach: str
    time_complexity: str
    space_complexity: str
    explanation: str
    code_skeleton: Optional[str] = None
    optimal: bool = False
    
    model_config = ConfigDict(extra='allow')

class CodingBreakdown(BaseModel):
    """Complete JSON Format 3 - Coding Interview Breakdown"""
    problem_id: str
    title: str
    difficulty: str  # Accept any case: easy/Easy/EASY
    problem_statement: str
    constraints: List[str] = Field(default_factory=list)
    examples: List[Dict[str, Any]] = Field(default_factory=list)
    test_cases: List[TestCase] = Field(default_factory=list)
    solution_approaches: List[SolutionApproach] = Field(default_factory=list)
    hints: List[str] = Field(default_factory=list)
    assumptions: List[str] = Field(default_factory=list)
    common_pitfalls: List[str] = Field(default_factory=list)
    related_topics: List[str] = Field(default_factory=list)
    companies: List[str] = Field(default_factory=list)
    follow_up_variations: List[str] = Field(default_factory=list)
    generated_at: str = Field(default_factory=lambda: datetime.now().isoformat())
    
    @field_validator('test_cases', mode='before')
    @classmethod
    def ensure_test_cases_list(cls, v):
        """Ensure test_cases is always a list"""
        if v is None:
            return []
        return v
    
    @field_validator('solution_approaches', mode='before')
    @classmethod
    def ensure_approaches_list(cls, v):
        """Ensure solution_approaches is always a list"""
        if v is None:
            return []
        return v
    
    model_config = ConfigDict(
        extra='ignore',  # Ignore extra fields from AI
        str_strip_whitespace=True,  # Strip whitespace from strings
    )