"""Test script for the citizen chatbot."""
import requests
import json
from typing import Dict, Any, Optional

def test_chat(message: str, session_id: Optional[str] = None, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Send a test message to the chatbot."""
    url = "http://localhost:8001/api/v1/chat"
    headers = {"Content-Type": "application/json"}
    data = {
        "message": message,
        "session_id": session_id,
        "context": context
    }
    
    response = requests.post(url, headers=headers, json=data)
    return response.json()

def test_conversation_history(session_id: str) -> Dict[str, Any]:
    """Get the conversation history for a session."""
    url = f"http://localhost:8001/api/v1/chat/{session_id}"
    response = requests.get(url)
    return response.json()

def test_faqs() -> Dict[str, Any]:
    """Get all FAQs."""
    url = "http://localhost:8001/api/v1/content/faqs"
    response = requests.get(url)
    return response.json()

def test_procedures() -> Dict[str, Any]:
    """Get all procedures."""
    url = "http://localhost:8001/api/v1/content/procedures"
    response = requests.get(url)
    return response.json()

def wait_for_server():
    """Wait for the server to be ready."""
    import time
    import requests
    
    max_attempts = 30
    print("Checking server health...")
    for attempt in range(max_attempts):
        try:
            print(f"Attempt {attempt + 1}/{max_attempts}...")
            response = requests.get("http://localhost:8001/api/v1/health")
            if response.status_code == 200:
                data = response.json()
                print(f"Server status: {data.get('status')}")
                if data.get('status') == 'healthy':
                    return True
            time.sleep(1)
        except requests.exceptions.ConnectionError:
            print("Server not responding yet...")
            time.sleep(1)
    return False

def main():
    """Run test cases for the chatbot."""
    import subprocess
    import time
    import sys
    
    # Start the server in a separate process with output
    server_process = subprocess.Popen(
        ["python", "run.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
        universal_newlines=True
    )
    
    # Start output threads
    def print_output(pipe, name):
        for line in pipe:
            print(f"{name}: {line.strip()}")
    
    import threading
    stdout_thread = threading.Thread(target=print_output, args=(server_process.stdout, "Server"))
    stderr_thread = threading.Thread(target=print_output, args=(server_process.stderr, "Error"))
    stdout_thread.daemon = True
    stderr_thread.daemon = True
    stdout_thread.start()
    stderr_thread.start()
    
    # Wait for the server to be ready
    print("Waiting for server to start...")
    if not wait_for_server():
        print("Server failed to start")
        server_process.kill()
        sys.exit(1)
    
    try:
        # Test basic chat functionality
        print("\nTesting chat with a basic question...")
        response = test_chat("¿Cómo puedo obtener mi CURP?")
        print(f"Response: {json.dumps(response, indent=2, ensure_ascii=False)}")

        # Test getting FAQs
        print("\nTesting FAQ retrieval...")
        faqs = test_faqs()
        print(f"Found {len(faqs)} FAQs")
        if faqs:
            print("First FAQ:", json.dumps(faqs[0], indent=2, ensure_ascii=False))

        # Test getting procedures
        print("\nTesting procedure retrieval...")
        procedures = test_procedures()
        print(f"Found {len(procedures)} procedures")
        if procedures:
            print("First procedure:", json.dumps(procedures[0], indent=2, ensure_ascii=False))

        # Test conversation with context
        print("\nTesting chat with context...")
        context = {"location": "Tlaxcala", "service": "trámites vehiculares"}
        response = test_chat(
            "¿Qué necesito para renovar mi licencia?",
            context=context
        )
        print(f"Response with context: {json.dumps(response, indent=2, ensure_ascii=False)}")

        # Test conversation history
        if response.get("session_id"):
            print("\nTesting conversation history...")
            history = test_conversation_history(response["session_id"])
            print(f"Conversation history: {json.dumps(history, indent=2, ensure_ascii=False)}")
            
    except Exception as e:
        print(f"\nError during tests: {e}")
    finally:
        print("\nShutting down server...")
        server_process.terminate()
        server_process.wait(timeout=5)
        
        # Force kill if server is still running
        if server_process.poll() is None:
            server_process.kill()

if __name__ == "__main__":
    main()