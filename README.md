# 🎯 Interview Practice App

AI-powered interview preparation system using OpenAI GPT models and advanced prompt engineering.

## 📋 Features

### ✅ Phase 1: Foundation (COMPLETE)
- Full project structure with modular architecture
- Virtual environment with dependency management
- Configuration system with environment variables
- Pydantic models for type safety
- Centralized logging (JSONL format)
- Error handling and session management
- OpenAI API integration with token tracking

### ✅ Phase 2: Core Requirements (COMPLETE)
- **25 Prompt Templates** across 5 interview types:
  - Coding (algorithms, data structures)
  - Behavioral (STAR method, soft skills)
  - System Design (architecture, scalability)
  - AI/ML (machine learning concepts)
  - Mock Screening (comprehensive interviews)
- **5 Prompt Techniques** for each type:
  - Zero-Shot (minimal context)
  - Few-Shot (example-based)
  - Chain-of-Thought (reasoning steps)
  - Role-Based (persona-driven)
  - Structured (strict schema)
- **Security Layers**:
  - Content filtering (prompt injection detection)
  - Hybrid rate limiting (time + token based)
  - Input validation
- **Advanced Settings Panel**:
  - Model selection (GPT-4o, GPT-4o-mini, GPT-4-turbo)
  - Temperature control (0.0 - 2.0)
  - Max tokens (100 - 4000)
  - Top-p nucleus sampling (0.0 - 1.0)
  - Frequency penalty (-2.0 - 2.0)
- **JSON Validation** with Pydantic models
- **Token Tracking & Cost Estimation**

### ⏳ Phase 3: Medium Tasks (IN PROGRESS)
- Multiple JSON output formats
- Enhanced UI components
- Validate & Regenerate functionality

### 🎯 Phase 4: Hard Tasks (PLANNED)
- Full chatbot mode (multi-turn conversations)
- Cloud deployment

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- OpenAI API key

### Installation

1. **Clone and navigate:**
```bash
cd interview-practice-app
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate  # Windows
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure API key:**
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

5. **Run the app:**
```bash
streamlit run app.py
```

## 📁 Project Structure
```
interview-practice-app/
├── app.py                          # Main Streamlit application
├── config/
│   ├── settings.py                 # Configuration constants
│   ├── prompts.py                  # Prompt loader
│   └── prompt_templates/           # 25 prompt files (5 types × 5 techniques)
├── models/
│   ├── settings.py                 # ModelConfig, UserSettings
│   ├── interview.py                # InterviewQuestionsList
│   ├── feedback.py                 # FeedbackEvaluation
│   └── coding.py                   # CodingBreakdown
├── core/
│   ├── openai_client.py            # OpenAI API wrapper
│   ├── prompt_engine.py            # Prompt management
│   ├── json_validator.py           # Response validation
│   └── token_tracker.py            # Usage tracking
├── security/
│   ├── content_filter.py           # Injection detection
│   └── rate_limiter.py             # Rate limiting
├── utils/
│   ├── logger.py                   # JSONL logging
│   ├── error_handler.py            # Error management
│   └── session_manager.py          # State management
└── logs/                           # Application logs
```

## 🎮 Usage

1. **Select Interview Type:**
   - Coding, Behavioral, System Design, AI/ML, or Mock Screening

2. **Choose Difficulty:**
   - Easy, Medium, or Hard

3. **Pick Prompt Technique:**
   - Few-Shot (recommended for consistency)
   - Zero-Shot (fastest)
   - Chain-of-Thought (detailed reasoning)
   - Role-Based (persona-driven)
   - Structured (maximum schema enforcement)

4. **Adjust Advanced Settings** (optional):
   - Model, temperature, tokens, etc.

5. **Generate Question:**
   - Click "Generate Question"
   - Review question, hints, pitfalls, and expected approach

## 📊 Current Statistics

- **25 Prompt Templates** loaded
- **5 Interview Types** supported
- **5 Prompt Techniques** per type
- **3 JSON Output Formats** (in progress)
- **Triple-Layer Security** (content filter, rate limiter, validation)

## 🔒 Security Features

- **Prompt Injection Detection:** Regex-based pattern matching
- **Rate Limiting:** 20 requests/min + 50k tokens/session
- **Input Validation:** 2000 character limit
- **Security Logging:** All violations logged to JSONL

## 💰 Cost Tracking

- Real-time token usage monitoring
- Cost estimation per request
- Session-wide budget tracking
- Model-specific pricing (GPT-4o, GPT-4o-mini, GPT-4-turbo)

## 📝 Development Log

- **Day 1:** Foundation - Project structure, OpenAI integration
- **Day 2:** Prompt engineering, security layers, question generation
- **Day 3:** All interview types, settings panel, testing
- **Day 4-6:** Planned - JSON formats, chatbot, deployment

## 🤝 Contributing

This is a learning project. Built systematically following software engineering best practices.

## 📄 License

Educational project - built as part of AI Engineering sprint.

## 🙏 Acknowledgments

- OpenAI for GPT models
- Streamlit for the UI framework
- Pydantic for data validation