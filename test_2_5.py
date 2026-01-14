import os
from dotenv import load_dotenv, find_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv(find_dotenv())

def test_best():
    api_key = os.getenv("GOOGLE_API_KEY")
    # Trying the most stable flash version
    model_name = "gemini-2.5-flash"
    print(f"Testing specifically: {model_name}")
    try:
        llm = ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=api_key,
            temperature=0.1
        )
        response = llm.invoke("Hola")
        print(f"✅ SUCCESS: {response.content}")
    except Exception as e:
        print(f"❌ FAILED: {str(e)[:200]}")

if __name__ == "__main__":
    test_best()
