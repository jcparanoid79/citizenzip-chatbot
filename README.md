# Citizen Chatbot API Management System

This project provides a comprehensive API management system for the Tlaxcala citizen services chatbot, transforming the existing command-line application into a fully managed web service.

## How It Works

The chatbot uses a Retrieval-Augmented Generation (RAG) model to provide accurate and context-aware responses. Here's a step-by-step overview of the process:

1.  **User Query**: A user sends a message through the API.
2.  **Document Retrieval**: The system retrieves the most relevant documents from a knowledge base of government procedures and FAQs.
3.  **Response Generation**: The retrieved documents and the user's query are passed to Google's Gemini AI, which generates a comprehensive and accurate response.
4.  **Conversation History**: The entire conversation is stored in a PostgreSQL database, allowing the chatbot to maintain context and improve future interactions.

## Features

- **RESTful API**: A full-featured API for chatbot interaction, content management, and analytics.
- **Conversation History**: Persistent storage of chat sessions and messages in a PostgreSQL database.
- **Content Management**: Administrative endpoints to manage FAQs and procedures, allowing for easy updates to the knowledge base.
- **Analytics**: Endpoints for monitoring usage statistics and conversation analytics.
- **Authentication**: Secure JWT-based authentication with role-based access control (admin/user).
- **Scalability**: Containerized deployment with Docker and Docker Compose for easy scaling and management.

## Architecture

The system is built on a modern and scalable architecture:

- **FastAPI**: A high-performance web framework for building the RESTful API.
- **PostgreSQL**: A robust relational database for storing all application data.
- **Redis**: An in-memory data store used for session management and caching.
- **LangChain and ChromaDB**: The core components of the RAG system, used for document retrieval and vector storage.
- **Google's Gemini AI**: The advanced language model that powers the chatbot's natural language understanding and generation capabilities.

For a more detailed explanation of the architecture, please see the `ARCHITECTURE.md` file.

## API Endpoints

The API is organized into several logical sections:

### Chat Endpoints
- `POST /api/v1/chat`: Send a message to the chatbot.
- `GET /api/v1/chat/{session_id}`: Retrieve the conversation history for a specific session.
- `DELETE /api/v1/chat/{session_id}`: Clear the conversation history for a specific session.

### Content Management Endpoints
- `GET /api/v1/content/faqs`: List all frequently asked questions.
- `POST /api/v1/content/faqs`: Create a new FAQ (admin only).
- `PUT /api/v1/content/faqs/{id}`: Update an existing FAQ (admin only).
- `DELETE /api/v1/content/faqs/{id}`: Delete an FAQ (admin only).
- `GET /api/v1/content/procedures`: List all government procedures.
- `POST /api/v1/content/procedures`: Create a new procedure (admin only).

### Analytics Endpoints
- `GET /api/v1/analytics/usage`: Get usage statistics (admin only).
- `GET /api/v1/analytics/conversations`: Get conversation analytics (admin only).

### System Endpoints
- `GET /api/v1/health`: Health check for the system.
- `GET /api/v1/status`: Get the current status of the system.

## Database

The application uses a PostgreSQL database to store all persistent data. The database schema is organized into the following tables:

- `users`: Stores user information and credentials.
- `chat_sessions`: Manages conversation sessions.
- `chat_messages`: Stores individual chat messages.
- `faqs`: Contains all frequently asked questions.
- `procedures`: Holds all government procedure documents.
- `analytics`: Stores usage metrics and analytics data.

For a detailed view of the database schema, please refer to the `DATABASE_SCHEMA.md` file.

## Setup and Installation

### Prerequisites
- Python 3.11+
- Docker and Docker Compose
- A Google API Key for Gemini AI

### Environment Variables
Create a `.env` file in the root of the project with the following variables:
```
GOOGLE_API_KEY=your_google_api_key
SECRET_KEY=your-super-secret-key-change-in-production
DATABASE_URL=postgresql://chatbot:password@db:5432/citizen_chatbot
REDIS_URL=redis://localhost:6379
```

### Installation Steps
1.  Clone the repository.
2.  Install the required Python dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Set up the environment variables in the `.env` file.
4.  Run the application using Docker Compose:
    ```bash
    docker-compose up --build
    ```

### Running Locally
For development purposes, you can run the application locally without Docker:
```bash
uvicorn api.main:app --reload
```

## API Documentation

Interactive API documentation is available at the `/docs` endpoint when the server is running.

## License

This project is licensed under the MIT License.
