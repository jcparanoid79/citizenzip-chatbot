# Architecture for the Citizen Services Chatbot

This document outlines the architecture for a RAG-based citizen services chatbot, transforming the existing command-line application into a fully managed web service.

## System Components

The system is composed of several key components that work together to deliver a seamless user experience:

- **FastAPI Web Framework**: Provides a robust and high-performance RESTful API for all chatbot interactions, content management, and analytics.
- **PostgreSQL Database**: Serves as the persistent data store for conversation histories, user data, FAQs, and government procedures.
- **Redis**: Used for session management and caching to improve performance and scalability.
- **LangChain and ChromaDB**: Form the core of the Retrieval-Augmented Generation (RAG) system, enabling the chatbot to retrieve relevant information from the knowledge base.
- **Google's Gemini AI**: The large language model (LLM) responsible for natural language processing and generating human-like responses.

## Data Flow Diagram

The following diagram illustrates the flow of data from the user query to the final response:

```
+-----------------+      +-----------------------+      +-------------------+
|   User Query    |----->|      FastAPI API      |----->|      LangChain    |
+-----------------+      |      (Chat Endpoint)  |      |      Retriever    |
                         +-----------------------+      +-------------------+
                                   ^                             |
                                   |                             v
                         +-----------------------+      +-------------------+
                         |   PostgreSQL Database |<-----|        LLM        |
                         | (Conversation History)|      |   (Gemini AI)     |
                         +-----------------------+      +-------------------+
                                                                 ^
                                                                 |
                                                       +-----------------------+
                                                       |  ChromaDB Vector Store|
                                                       +-----------------------+
                                                                 ^
                                                                 |
                                                       +-----------------------+
                                                       |   Knowledge Base      |
                                                       | (Docs, FAQs from DB)  |
                                                       +-----------------------+
```

## Key Components in Detail

*   **Knowledge Base**: A curated collection of government procedures and frequently asked questions, stored in the PostgreSQL database and loaded into the vector store.
*   **ChromaDB Vector Store**: An in-memory vector store that stores embeddings of the knowledge base documents for fast and efficient retrieval.
*   **LangChain Retriever**: The core of the RAG system. It retrieves relevant documents from the vector store based on the user's query.
*   **LLM (Gemini AI)**: A large language model that generates a response based on the retrieved documents and the user's query.
*   **Database Schema**: The database is structured with tables for users, chat sessions, messages, FAQs, procedures, and analytics. For a detailed schema, see `DATABASE_SCHEMA.md`.

## Implementation and Maintenance

*   **Initial Setup**: On startup, the system initializes the database, loads the knowledge base documents from the database, and builds the ChromaDB vector store.
*   **Query Handling**: When a user sends a message, the FastAPI endpoint processes the request, the LangChain retriever finds the most relevant documents, and the LLM generates an answer. The conversation is then stored in the PostgreSQL database.
*   **Maintenance**: The knowledge base can be updated through the content management endpoints, and the vector store is rebuilt to reflect any changes.
