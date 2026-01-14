import os
import logging
from dotenv import load_dotenv, find_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv(find_dotenv())

def check_pro_models():
    api_key = os.getenv("GOOGLE_API_KEY")
    # Selection of high-tier/pro models from the list
    pro_models = [
        "gemini-2.5-pro",
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-pro-latest"
    ]
    
    print("--- Diagnostic: Testing Pro/High-tier Models ---")
    
    for model_name in pro_models:
        print(f"\nTesting: {model_name}...")
        try:
            llm = ChatGoogleGenerativeAI(
                model=model_name,
                google_api_key=api_key,
                temperature=0.1
            )
            response = llm.invoke("Responde brevemente: ¿Cuál es el modelo que estás usando?")
            print(f"✅ SUCCESS: {response.content}")
        except Exception as e:
            print(f"❌ FAILED: {type(e).__name__}")
            # print(f"   Details: {str(e)[:100]}...")

if __name__ == "__main__":
    check_pro_models()
