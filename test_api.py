# test_api.py
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv('OPENAI_API_KEY')
print(f"API Key found: {api_key[:10]}...{api_key[-4:]}" if api_key else "❌ No API key")

try:
    client = OpenAI(api_key=api_key)
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": "Say 'API working!' in JSON format with key 'status'"}
        ],
        response_format={"type": "json_object"},
        max_tokens=100
    )
    
    print("✅ API WORKING!")
    print(f"Response: {response.choices[0].message.content}")
    print(f"Tokens used: {response.usage.total_tokens}")
    
except Exception as e:
    print(f"❌ ERROR: {type(e).__name__}")
    print(f"Message: {str(e)}")