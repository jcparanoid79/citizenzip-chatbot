import os
import logging
from dotenv import load_dotenv, find_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv(find_dotenv())

def check_gemini():
    api_key = os.getenv("GOOGLE_API_KEY")
    model_name = "gemini-pro"
    print(f"Testing model: {model_name}...")
    try:
        llm = ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            temperature=0.1
        )
        response = llm.invoke("Test")
        print(f"✅ SUCCESS: {response.content}")
    except Exception as e:
        print(f"❌ FAILED: {type(e).__name__} - {str(e)}")

if __name__ == "__main__":
    check_gemini()
