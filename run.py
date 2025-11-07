"""Run the FastAPI server."""
import uvicorn
import logging
import sys
from pathlib import Path

# Add project root to Python path
# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))
logging.basicConfig(level=logging.INFO)

def run_server():
    """Run the FastAPI server."""
    logging.basicConfig(level=logging.INFO)
    uvicorn.run(
        "api.main:app",
        host="127.0.0.1",
        port=8001,  # Use port 8001 instead of 8000
        reload=False,  # Disable reload to prevent shutdown
        log_level="info"
    )

if __name__ == "__main__":
    run_server()