#!/usr/bin/env python3
"""
Test the OpenAI key that's ACTUALLY in the .env file
"""

import os

print("=" * 70)
print("🔍 TESTING KEY FROM .ENV FILE DIRECTLY")
print("=" * 70)

# Read .env file manually (bypass environment variable)
env_key = None

if os.path.exists('.env'):
    with open('.env', 'r') as f:
        for line in f:
            if line.strip().startswith('OPENAI_API_KEY='):
                env_key = line.split('=', 1)[1].strip()
                # Remove quotes if present
                env_key = env_key.strip('"').strip("'")
                break

if not env_key:
    print("❌ Could not find OPENAI_API_KEY in .env file!")
    exit(1)

print(f"\n✅ Found key in .env: {env_key[:10]}...{env_key[-4:]}")
print(f"   Length: {len(env_key)} characters")
print()

# Test this specific key
try:
    from openai import OpenAI
    
    print("Testing this key with OpenAI API...")
    client = OpenAI(api_key=env_key)
    
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "user", "content": "Say 'hello'"}
        ],
        max_tokens=10
    )
    
    result = response.choices[0].message.content
    tokens = response.usage.total_tokens
    
    print(f"\n✅✅✅ THIS KEY WORKS! ✅✅✅")
    print(f"   Response: {result}")
    print(f"   Tokens: {tokens}")
    print()
    print("=" * 70)
    print("SOLUTION:")
    print("=" * 70)
    print()
    print("This key (from .env file) HAS CREDITS and WORKS!")
    print("The problem is your system environment variable is overriding it.")
    print()
    print("FIX:")
    print("1. Close ALL terminal windows")
    print("2. Close VS Code / PyCharm / any IDE")
    print("3. Reopen and run: streamlit run src/app.py")
    print()
    print("OR update your .env file with this key:")
    print(f"   OPENAI_API_KEY={env_key}")
    print()
    
except Exception as e:
    error_str = str(e)
    print(f"\n❌ THIS KEY ALSO FAILS!")
    print(f"   Error: {error_str}")
    print()
    
    if "429" in error_str:
        print("Both keys have no credits. Solutions:")
        print()
        print("1. Add credits at: https://platform.openai.com/account/billing")
        print("2. Check project limits: https://platform.openai.com/settings/organization/limits")
        print("3. Use Groq instead (FREE!): Select Groq in the UI")

print("=" * 70)
