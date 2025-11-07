# Database Guide for Citizen Chatbot API

This guide explains what the database is for, how it works, and what you need to know as a beginner.

## What is the Database For?

The database serves several important purposes in the chatbot system:

### 1. **Conversation History Storage**
- Saves all chat conversations between users and the bot
- Allows users to continue conversations later
- Helps track user interactions over time

### 2. **User Management**
- Stores admin accounts for content management
- Manages user permissions and roles
- Tracks who can access administrative features

### 3. **Content Management**
- Stores FAQs (Frequently Asked Questions)
- Manages government procedure documents
- Allows administrators to update information without changing code

### 4. **Analytics and Monitoring**
- Tracks how many people use the chatbot
- Records which questions are asked most often
- Monitors system performance and usage patterns

## Database Components Explained

### Tables in the Database:

1. **`users` table**: Stores admin and user account information
2. **`chat_sessions` table**: Keeps track of conversation sessions
3. **`chat_messages` table**: Stores individual messages in conversations
4. **`faqs` table**: Stores frequently asked questions and answers
5. **`procedures` table**: Stores government procedure documents
6. **`analytics` table**: Stores usage statistics and metrics

## Database Options Available

### Option 1: SQLite (Simplest - Recommended for beginners)
- **What it is**: A lightweight database that stores everything in one file
- **Pros**: Easy to set up, no separate server needed, perfect for testing
- **Cons**: Not suitable for very high traffic applications
- **Used by default** in the installation guide

### Option 2: PostgreSQL (More advanced - For production)
- **What it is**: A powerful, professional database server
- **Pros**: Better performance, handles many users, more features
- **Cons**: Requires separate installation and setup
- **Used when running with Docker**

## Dependencies Needed for Database

### For SQLite (Beginner-friendly):
The installation guide already includes these in requirements.txt:
```
sqlalchemy==2.0.23  # Database toolkit
```
SQLite comes built-in with Python, so no additional installation needed.

### For PostgreSQL (Production-ready):
The installation guide includes:
```
psycopg2-binary==2.9.9  # PostgreSQL adapter
sqlalchemy==2.0.23      # Database toolkit
```

## How to Set Up Each Database Option

### 1. SQLite Setup (Easiest - Already Configured)
- **No installation needed** - it works automatically
- Creates a file called `citizen_chatbot.db` in your project folder
- Perfect for testing and small applications

### 2. PostgreSQL Setup (For Production)

#### Manual Installation:
1. Download PostgreSQL from: https://www.postgresql.org/download/
2. Install with default settings
3. Create a database user and database
4. Update your `.env` file:
   ```
   DATABASE_URL=postgresql://username:password@localhost/citizen_chatbot
   ```

#### Using Docker (Easier):
- The `docker-compose.yml` file automatically sets up PostgreSQL
- No manual installation needed
- Just run: `docker-compose up --build`

## Database Configuration in .env File

### For SQLite (Default):
```
DATABASE_URL=sqlite:///./citizen_chatbot.db
```

### For PostgreSQL:
```
DATABASE_URL=postgresql://chatbot:password@localhost/citizen_chatbot
```

## What Happens When You Start the Application

1. **Database Tables Creation**: The application automatically creates all necessary tables when it starts
2. **Data Loading**: The system loads FAQs and procedure documents into the database
3. **Connection**: The chatbot connects to the database to save and retrieve information

## Do You Need a Database to Use the Basic Chatbot?

### For Basic Testing: NO
- The chatbot can work without a database for simple testing
- Responses will work, but no conversation history will be saved
- Good for testing the AI functionality

### For Full Functionality: YES
- To save conversation history
- To manage content (FAQs, procedures)
- To track usage and analytics
- To have user accounts and admin features

## Simple vs Full Setup Comparison

| Feature | SQLite Setup | PostgreSQL Setup |
|---------|--------------|------------------|
| Difficulty | Very Easy | Moderate |
| Performance | Good for testing | Excellent |
| Data Persistence | File-based | Server-based |
| Multiple Users | Limited | Excellent |
| Production Ready | No | Yes |
| Installation Required | No | Yes |

## How to Check if Database is Working

When you start the application, you should see messages like:
```
INFO:     Initializing chatbot components...
INFO:     Chatbot components initialized successfully
```

If there are database errors, you'll see error messages in the terminal.

## Troubleshooting Database Issues

### Common Issues:
1. **"Database connection failed"**: Check your DATABASE_URL in .env file
2. **"Permission denied"**: Make sure your database file/folder has write permissions
3. **"Table doesn't exist"**: The application should create tables automatically on startup

### Quick Fixes:
1. Delete the database file (citizen_chatbot.db) and restart the application
2. Check that your .env file is properly formatted
3. Make sure your virtual environment is activated

## Summary for Beginners

- **For learning and testing**: Use SQLite (it's already configured and easiest)
- **For production use**: Use PostgreSQL with Docker (most reliable)
- **Dependencies**: Already included in requirements.txt
- **No manual database setup needed**: The application handles it automatically
- **The database makes your chatbot "smarter"** by remembering conversations and tracking usage

The database is optional for basic testing but essential for a full-featured chatbot system!