# test_api.py
import os
from dotenv import load_dotenv
from openai import OpenAI
from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL

load_dotenv()

def test_api():
    print(f"API Key: {DEEPSEEK_API_KEY[:10]}...")
    print(f"Base URL: {DEEPSEEK_BASE_URL}")
    print(f"Model: {DEEPSEEK_MODEL}")
    
    client = OpenAI(
        api_key=DEEPSEEK_API_KEY,
        base_url=DEEPSEEK_BASE_URL
    )
    
    try:
        response = client.chat.completions.create(
            model=DEEPSEEK_MODEL,
            messages=[
                {"role": "user", "content": "Hello, say 'API works!'"}
            ]
        )
        print(f"✅ API 响应: {response.choices[0].message.content}")
        return True
    except Exception as e:
        print(f"❌ API 错误: {e}")
        return False

if __name__ == "__main__":
    test_api()