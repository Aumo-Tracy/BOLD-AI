# models/settings.py
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Literal

class ModelConfig(BaseModel):
    """OpenAI model configuration with validation"""
    model: Literal['gpt-4o', 'gpt-4o-mini', 'gpt-4-turbo'] = 'gpt-4o-mini'
    temperature: float = Field(0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(2000, ge=100, le=4000)
    top_p: float = Field(0.9, ge=0.0, le=1.0)
    frequency_penalty: float = Field(0.0, ge=-2.0, le=2.0)
    
    @field_validator('temperature')
    @classmethod
    def round_temperature(cls, v):
        """Round temperature to 1 decimal place"""
        return round(v, 1)
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "model": "gpt-4o-mini",
                "temperature": 0.7,
                "max_tokens": 2000,
                "top_p": 0.9,
                "frequency_penalty": 0.0
            }
        }
    )

class UserSettings(BaseModel):
    """Complete user session settings"""
    model_config_settings: ModelConfig = Field(default_factory=ModelConfig)
    interview_type: Literal['coding', 'behavioral', 'system_design', 'ai_ml', 'mock_screening'] = 'coding'
    difficulty: Literal['easy', 'medium', 'hard'] = 'medium'
    prompt_technique: Literal['zero_shot', 'few_shot', 'chain_of_thought', 'role_based', 'structured'] = 'few_shot'
    locked: bool = False
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "interview_type": "coding",
                "difficulty": "medium",
                "prompt_technique": "few_shot",
                "locked": False
            }
        }
    )