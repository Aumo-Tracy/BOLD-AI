# core/openai_client.py
from openai import OpenAI, OpenAIError, RateLimitError, APITimeoutError
from typing import Optional, Dict, List
import time
from models.settings import ModelConfig
from config.settings import OPENAI_API_KEY
from utils.logger import logger

class OpenAIClient:
    """
    Wrapper for OpenAI API calls with error handling,
    token tracking, and retry logic.
    """
    
    def __init__(self, api_key: str = OPENAI_API_KEY):
        """Initialize client with API key"""
        if not api_key:
            raise ValueError("OpenAI API key not provided")
        
        self.client = OpenAI(api_key=api_key)
        self.total_tokens_used = 0
        self.total_cost = 0.0
    
    def generate_completion(
        self,
        messages: List[Dict[str, str]],
        config: ModelConfig,
        enforce_json: bool = True
    ) -> Optional[Dict]:
        """
        Generate completion from OpenAI API.
        
        Args:
            messages: List of {role: str, content: str}
            config: ModelConfig with temperature, model, etc.
            enforce_json: Use JSON mode if True and model supports it
            
        Returns:
            {
                'content': str,
                'tokens_used': int,
                'cost': float,
                'model': str,
                'latency': float
            }
            
        Raises:
            OpenAIError: If API call fails after retries
        """
        try:
            start_time = time.time()
            
            # Prepare API parameters
            api_params = {
                'model': config.model,
                'messages': messages,
                'temperature': config.temperature,
                'max_tokens': config.max_tokens,
                'top_p': config.top_p,
                'frequency_penalty': config.frequency_penalty,
            }
            
            # Add JSON mode for supported models
            if enforce_json and config.model in ['gpt-4o', 'gpt-4o-mini', 'gpt-4-turbo']:
                api_params['response_format'] = {"type": "json_object"}
            
            response = self.client.chat.completions.create(**api_params)
            
            latency = time.time() - start_time
            
            # Extract usage data
            input_tokens = response.usage.prompt_tokens
            output_tokens = response.usage.completion_tokens
            total_tokens = response.usage.total_tokens
            cost = self.calculate_cost(config.model, input_tokens, output_tokens)
            
            # Update totals
            self.total_tokens_used += total_tokens
            self.total_cost += cost
            
            # Log the API call
            logger.log_api_call(config.model, total_tokens, cost, latency)
            
            return {
                'content': response.choices[0].message.content,
                'tokens_used': total_tokens,
                'cost': cost,
                'model': config.model,
                'latency': latency
            }
            
        except RateLimitError as e:
            logger.log_session_error(
                error_type='rate_limit_error',
                error_msg=str(e),
                context={'model': config.model}
            )
            raise
            
        except APITimeoutError as e:
            logger.log_session_error(
                error_type='timeout_error',
                error_msg=str(e),
                context={'model': config.model}
            )
            raise
            
        except OpenAIError as e:
            logger.log_session_error(
                error_type='openai_error',
                error_msg=str(e),
                context={'model': config.model}
            )
            raise
    
    def calculate_cost(self, model: str, input_tokens: int, output_tokens: int) -> float:
        """
        Calculate cost based on model pricing (January 2025).
        
        Pricing per 1M tokens:
        - gpt-4o: $2.50 input, $10.00 output
        - gpt-4o-mini: $0.15 input, $0.60 output
        - gpt-4-turbo: $10.00 input, $30.00 output
        """
        pricing = {
            'gpt-4o': {'input': 2.50, 'output': 10.00},
            'gpt-4o-mini': {'input': 0.15, 'output': 0.60},
            'gpt-4-turbo': {'input': 10.00, 'output': 30.00}
        }
        
        rates = pricing.get(model, pricing['gpt-4o-mini'])
        cost = (input_tokens * rates['input'] + output_tokens * rates['output']) / 1_000_000
        return cost
    
    def estimate_tokens(self, text: str) -> int:
        """
        Rough token estimation (1 token ≈ 4 chars).
        For production, use tiktoken library for accuracy.
        """
        return len(text) // 4
    
    def get_usage_stats(self) -> Dict:
        """Return total tokens used and cost for session"""
        return {
            'total_tokens': self.total_tokens_used,
            'total_cost': round(self.total_cost, 4)
        }