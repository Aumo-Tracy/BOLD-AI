# config/settings.py
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
BASE_DIR = Path(__file__).parent.parent
LOGS_DIR = BASE_DIR / 'logs'
SCHEMAS_DIR = BASE_DIR / 'schemas'
PROMPTS_DIR = BASE_DIR / 'config' / 'prompt_templates'

# OpenAI Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# Model Options
AVAILABLE_MODELS = ['gpt-4o', 'gpt-4o-mini', 'gpt-4-turbo']
DEFAULT_MODEL = 'gpt-4o-mini'

# Interview Types
INTERVIEW_TYPES = ['coding', 'behavioral', 'system_design', 'ai_ml', 'mock_screening']
DIFFICULTY_LEVELS = ['easy', 'medium', 'hard']
PROMPT_TECHNIQUES = ['zero_shot', 'few_shot', 'chain_of_thought', 'role_based', 'structured']

# Security Settings
MAX_INPUT_LENGTH = 2000
MAX_REQUESTS_PER_MINUTE = 20
MAX_TOKENS_PER_SESSION = 50000
RATE_LIMIT_WINDOW_SECONDS = 60

# Token Usage Thresholds
TOKEN_WARNING_THRESHOLD = 10000

# Ensure logs directory exists
LOGS_DIR.mkdir(exist_ok=True)