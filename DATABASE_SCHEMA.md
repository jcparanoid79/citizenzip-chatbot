# Database Schema - Table Structure Details

This document shows exactly how each database table is structured, with field names, data types, and purposes.

## 1. `users` Table
Stores information about system users (administrators and regular users)

| Column Name | Data Type | Constraints | Description |
|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique identifier for each user |
| username | VARCHAR(50) | UNIQUE, NOT NULL | User's login name |
| email | VARCHAR(100) | UNIQUE, NOT NULL | User's email address |
| hashed_password | VARCHAR(255) | NOT NULL | Securely hashed password |
| role | VARCHAR(20) | DEFAULT 'user' | User role: 'admin' or 'user' |
| is_active | BOOLEAN | DEFAULT TRUE | Whether the account is active |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | When the account was created |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | When the account was last updated |

**Example Data:**
```
id: 1
username: "admin"
email: "admin@tlaxcala.gob.mx"
hashed_password: "$2b$12$..."
role: "admin"
is_active: TRUE
created_at: "2024-01-01 10:00"
updated_at: "2024-01-01 10:00"
```

## 2. `chat_sessions` Table
Stores conversation sessions between users and the chatbot

| Column Name | Data Type | Constraints | Description |
|-------------|-----------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique identifier for each session |
| session_id | VARCHAR(100) | UNIQUE, NOT NULL | Session identifier (UUID) |
| user_id | INTEGER | FOREIGN KEY (users.id), NULLABLE | Link to user who started session |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | When the session started |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | When the session was last updated |
| is_active | BOOLEAN | DEFAULT TRUE | Whether the session is still active |

**Example Data:**
```
id: 1
session_id: "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
user_id: 1
created_at: "2024-01-01 10:30:00"
updated_at: "2024-01-01 10:35:00"
is_active: TRUE
```

## 3. `chat_messages` Table
Stores individual messages in each conversation session

| Column Name | Data Type | Constraints | Description |
|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique identifier for each message |
| session_id | INTEGER | FOREIGN KEY (chat_sessions.id), NOT NULL | Link to the session this message belongs to |
| role | VARCHAR(10) | DEFAULT 'user' | Who sent the message: 'user' or 'assistant' |
| content | TEXT | NOT NULL | The actual message content |
| timestamp | DATETIME | DEFAULT CURRENT_TIMESTAMP | When the message was sent |
| source_document | VARCHAR(255) | NULLABLE | Which document the bot used to answer |
| needs_human_handoff | BOOLEAN | DEFAULT FALSE | Whether human assistance is needed |

**Example Data:**
```
id: 1
session_id: 1
role: "user"
content: "¿Cómo obtengo mi acta de nacimiento?"
timestamp: "2024-01-01 10:30:15"
source_document: "docs/procedures/acta_nacimiento.md"
needs_human_handoff: FALSE
```

## 4. `faqs` Table
Stores frequently asked questions and their answers

| Column Name | Data Type | Constraints | Description |
|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique identifier for each FAQ |
| topic | VARCHAR(255) | NOT NULL | Main topic/category of the FAQ |
| question | TEXT | NOT NULL | The actual question |
| answer | TEXT | NOT NULL | The answer to the question |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | When the FAQ was created |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | When the FAQ was last updated |
| is_active | BOOLEAN | DEFAULT TRUE | Whether the FAQ is currently active |

**Example Data:**
```
id: 1
topic: "Acta de Nacimiento"
question: "¿Cómo obtengo una copia certificada de mi acta de nacimiento en línea?"
answer: "Plataforma: Es un trámite federal que se realiza en gob.mx/ActaNacimiento..."
created_at: "2024-01-01 09:00:00"
updated_at: "2024-01-01 09:00:00"
is_active: TRUE
```

## 5. `procedures` Table
Stores government procedure documents

| Column Name | Data Type | Constraints | Description |
|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique identifier for each procedure |
| title | VARCHAR(255) | NOT NULL | Title of the procedure |
| filename | VARCHAR(255) | NOT NULL | Name of the file containing the procedure |
| content | TEXT | NOT NULL | The full content of the procedure |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | When the procedure was added |
| updated_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | When the procedure was last updated |
| is_active | BOOLEAN | DEFAULT TRUE | Whether the procedure is currently active |

**Example Data:**
```
id: 1
title: "Constancia de No Antecedentes Penales"
filename: "constancia_no_antecedentes.md"
content: "# Constancia de No Antecedentes Penales\n\nDependencia: Procuraduría General de Justicia..."
created_at: "2024-01-01 09:00:00"
updated_at: "2024-01-01 09:00:00"
is_active: TRUE
```

## 6. `analytics` Table
Stores usage statistics and metrics

| Column Name | Data Type | Constraints | Description |
|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique identifier for each metric |
| metric_name | VARCHAR(100) | NOT NULL | Name of the metric being tracked |
| metric_value | TEXT | NOT NULL | Value of the metric (can be JSON) |
| timestamp | DATETIME | DEFAULT CURRENT_TIMESTAMP | When the metric was recorded |
| session_id | VARCHAR(100) | NULLABLE | Link to the session that generated this metric |

**Example Data:**
```
id: 1
metric_name: "total_queries"
metric_value: "150"
timestamp: "2024-01-01 10:30:00"
session_id: "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
```

## Database Relationships

```
users (1) ←→ (0..n) chat_sessions
chat_sessions (1) ←→ (0..n) chat_messages
analytics → (0..1) chat_sessions (optional)
```

## Sample Queries

**Get all messages for a specific session:**
```sql
SELECT * FROM chat_messages 
WHERE session_id = 1 
ORDER BY timestamp;
```

**Count active users:**
```sql
SELECT COUNT(*) FROM users WHERE is_active = TRUE;
```

**Get most recent FAQ:**
```sql
SELECT * FROM faqs 
WHERE is_active = TRUE 
ORDER BY created_at DESC 
LIMIT 10;
```

This schema provides a complete structure for managing the citizen chatbot system with full conversation history, content management, and analytics capabilities.