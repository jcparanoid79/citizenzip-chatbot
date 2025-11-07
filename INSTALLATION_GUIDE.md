# Step-by-Step Installation Guide for Citizen Chatbot API

This guide will walk you through setting up the API management system from scratch, even if you're new to programming.

## Prerequisites (What you need first)

### 1. Install Python (Step 1)
- Go to https://www.python.org/downloads/
- Download Python 3.11 or higher
- During installation, **check "Add Python to PATH"** (very important!)
- Click "Install Now"
- After installation, open Command Prompt (Windows) or Terminal (Mac/Linux) and type:
  ```
  python --version
  ```
  You should see something like "Python 3.11.x"

### 2. Install Git (Step 2)
- Go to https://git-scm.com/downloads
- Download and install Git
- This will let you copy the project files

### 3. Get Your Google API Key (Step 3)
- Go to https://aistudio.google.com/
- Create an account or sign in
- Create a new API key for Gemini AI
- Copy the API key (you'll need it later)

## Setting Up the Project (Step-by-Step)

### Step 1: Download the Project Files
1. Open Command Prompt (Windows) or Terminal (Mac/Linux)
2. Navigate to your Desktop:
   ```
   cd Desktop
   ```
3. Create a new folder for the project:
   ```
   mkdir citizen-chatbot
   cd citizen-chatbot
   ```

### Step 2: Create the Project Structure
Create these files and folders manually in your `citizen-chatbot` folder:

```
citizen-chatbot/
├── src/
│   └── main.py
├── api/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── services.py
│   ├── auth.py
│   └── routers/
│       ├── __init__.py
│       ├── chat.py
│       ├── content.py
│       └── analytics.py
├── data/
│   └── faqs.json
├── docs/
│   └── procedures/
├── .env
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── README.md
└── INSTALLATION_GUIDE.md
```

### Step 3: Install Python Dependencies
1. Open Command Prompt/Terminal
2. Navigate to your project folder:
   ```
   cd Desktop/citizen-chatbot
   ```
3. Create a virtual environment (recommended):
   ```
   python -m venv venv
   ```
4. Activate the virtual environment:
   - **Windows:** `venv\Scripts\activate`
   - **Mac/Linux:** `source venv/bin/activate`
5. Install the required packages:
   ```
   pip install fastapi uvicorn python-dotenv langchain langchain-google-genai langchain-community langchain-huggingface chromadb pydantic sqlalchemy psycopg2-binary redis python-jose[cryptography] passlib[bcrypt] python-multipart
   ```

### Step 4: Set Up Environment Variables
Create a file called `.env` in your project folder with this content:
```
GOOGLE_API_KEY=your_actual_google_api_key_here
SECRET_KEY=your-super-secret-key-change-in-production
DATABASE_URL=sqlite:///./citizen_chatbot.db
```

Replace `your_actual_google_api_key_here` with the API key you got from Google AI Studio.

### Step 5: Create the Requirements File
Create `requirements.txt` with:
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-dotenv==1.0.0
langchain==0.0.31
langchain-google-genai==0.0.7
langchain-community==0.0.20
langchain-huggingface==0.0.1
chromadb==0.4.22
pydantic==2.5.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
redis==5.0.1
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
```

### Step 6: Install All Dependencies
1. Make sure you're in the project folder
2. Make sure your virtual environment is activated
3. Run:
   ```
   pip install -r requirements.txt
   ```

## Running the Application (Simple Method)

### Method 1: Without Docker (Easier for beginners)

1. Make sure you have Python and all dependencies installed
2. Make sure your `.env` file has the correct Google API key
3. Open Command Prompt/Terminal and navigate to your project folder
4. Run the application:
   ```
   uvicorn api.main:app --reload
   ```
5. You should see something like:
   ```
   INFO:     Uvicorn running on http://127.0.0.1:8000
   ```
6. Open your browser and go to: `http://127.0.0.1:8000/docs`
   - This shows the API documentation
   - You can test the API endpoints here

### Method 2: With Docker (More advanced)

1. Install Docker Desktop: https://www.docker.com/products/docker-desktop/
2. Open Command Prompt/Terminal in your project folder
3. Run:
   ```
   docker-compose up --build
   ```
4. Wait for all services to start (might take a few minutes)
5. Open your browser and go to: `http://localhost:8000/docs`

## Using the API (How to interact with it)

### 1. Check if the API is working
- Go to: `http://127.0.0.1:8000/api/v1/health`
- You should see a response like:
  ```json
 {
    "status": "healthy",
    "timestamp": "2024-01-01T00:00:00.0000",
    "dependencies": {
      "vector_store": "ready",
      "llm": "available"
    }
  }
  ```

### 2. Chat with the bot (Simple way)
- Go to: `http://127.0.0.1:8000/docs`
- Find the `/api/v1/chat` endpoint
- Click "Try it out"
- Enter a question like:
  ```json
  {
    "message": "¿Cómo obtengo mi acta de nacimiento?"
  }
 ```
- Click "Execute"
- You'll get a response from the chatbot

### 3. Using API with curl (command line)
Open another Command Prompt/Terminal (while the server is running):
```
curl -X POST "http://127.0.0.1:8000/api/v1/chat" \
  -H "Content-Type: application/json" \
  -d "{\"message\": \"¿Cómo obtengo mi acta de nacimiento?\"}"
```

## Common Issues and Solutions

### Issue 1: "Module not found" errors
- Make sure you activated your virtual environment
- Make sure you installed all requirements with `pip install -r requirements.txt`

### Issue 2: "GOOGLE_API_KEY not found" error
- Check that your `.env` file is in the correct location
- Make sure the API key is correctly copied
- Restart your terminal after creating the `.env` file

### Issue 3: Port already in use
- The error might say "port 8000 already in use"
- Use a different port: `uvicorn api.main:app --reload --port 8001`

### Issue 4: API key not working
- Make sure your Google API key is valid
- Check if you have access to the Gemini API
- Try creating a new API key

## Testing Different Features

### 1. Test the chat functionality:
```
POST http://127.0.1:8000/api/v1/chat
Content-Type: application/json

{
  "message": "¿Qué trámites vehiculares puedo hacer en línea?"
}
```

### 2. Get API status:
```
GET http://127.0.0.1:8000/api/v1/status
```

### 3. Check health:
```
GET http://127.0.0.1:8000/api/v1/health
```

## Stopping the Application

To stop the running application, press `Ctrl + C` in the terminal where it's running.

## Next Steps

Once everything is working:
1. You can add more questions to `data/faqs.json`
2. You can add more procedure documents to `docs/procedures/`
3. You can integrate this API with a website or mobile app
4. You can set up the application to run automatically on your server

Congratulations! You now have a fully functional API management system for the citizen chatbot!