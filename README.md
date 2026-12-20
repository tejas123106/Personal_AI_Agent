
# Personal AI Agent

An intelligent multi-agent personal assistant powered by Large
Language Models (LLMs), Retrieval-Augmented Generation (RAG),
and LangGraph, designed to automate information retrieval,
personal productivity, and conversational tasks through Telegram.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![LangGraph](https://img.shields.io/badge/LangGraph-AI%20Agents-orange)
![Groq](https://img.shields.io/badge/Groq-Cloud%20LLM-red)
![Supabase](https://img.shields.io/badge/Supabase-Database-green)
![Tests](https://img.shields.io/badge/Tests-34%20Passed-brightgreen)
![Status](https://img.shields.io/badge/Status-In%20Development-yellow)


## 🚀 Live Demo

Personal AI Assistant is a cloud-deployed, multi-agent AI chatbot accessible through Telegram.

[![Try Live Chatbot](https://img.shields.io/badge/Telegram-Try_Live_Chatbot-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/PersonalAIassistant_NK_bot)

### Live Links

- 🤖 [Telegram AI Assistant](https://t.me/PersonalAIassistant_NK_bot)
- 🌐 [Live Backend](https://personal-ai-agent-8mpw.onrender.com)
- 🟢 [Backend Health Status](https://personal-ai-agent-8mpw.onrender.com/health)

### How to Use

1. Open the Telegram chatbot.
2. Click Start.
3. Review the privacy policy and provide consent.
4. Start interacting with the AI assistant.

**Note:** Gmail, Google Calendar and voice integration are currently unavailable for public users.


## Overview

Personal AI Agent is a multi-agent AI system that combines
conversational intelligence, document analysis, internet search,
personal productivity tools, and persistent memory into a
unified Telegram-based assistant.

The system integrates local and cloud-based language models
with specialized agents to provide context-aware responses
and automate everyday tasks.

## Key Features

| Feature | Description |
|---|---|
| AI Chat | Context-aware conversational assistant |
| Document RAG | Question answering using uploaded documents |
| Document Summarization | Extract important information from documents |
| Internet Search | Retrieve recent information using Tavily |
| YouTube Analysis | Transcript-based summarization and question answering |
| Gmail Integration | Retrieve and search emails using Google OAuth |
| Google Calendar | View schedules, meetings, and upcoming events |
| Long-Term Memory | Store and retrieve user-specific information |
| Conversation History | Persistent conversational context |
| Voice Assistant | Local speech-to-text and text-to-speech integration |
| Telegram Integration | Interact with the assistant through Telegram |
| Privacy Controls | External AI consent and user-specific access controls |
| Rate Limiting | Daily request limits and resource management |

## System Architecture

```mermaid
flowchart TD
    A[Telegram User] --> B[Telegram Bot]
    B --> C[Authentication and Privacy Controls]
    C --> D[Rate Limiting and Request Routing]

    D --> E[LangGraph Agent Workflow]
    D --> F[Controlled Cloud Services]

    E --> G[Chat Agent]
    E --> H[RAG Agent]
    E --> I[Search Agent]
    E --> J[YouTube Agent]

    F --> K[Gmail Service]
    F --> L[Calendar Service]
    F --> M[Cloud Chat and RAG]
    F --> N[Cloud Search and YouTube]

    G --> O[LLM Service]
    H --> O
    I --> O
    J --> O
    M --> O
    N --> O

    O --> P[Groq Cloud LLM]
    O --> Q[Ollama Local LLM]

    H --> R[ChromaDB]
    M --> S[Supabase PostgreSQL and pgvector]

    K --> T[Gmail API]
    L --> U[Google Calendar API]

    I --> V[Tavily Search API]
    J --> W[YouTube Transcript API]
    N --> V
    N --> W
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.11 |
| Backend Framework | FastAPI, Uvicorn |
| Agent Orchestration | LangGraph, LangChain |
| Cloud LLM | Groq - GPT OSS 20B |
| Local LLM | Ollama - Qwen 2.5 7B |
| Embedding Models | MiniLM, Nomic Embed Text |
| Embedding Runtime | Sentence Transformers, FastEmbed |
| Vector Storage | ChromaDB, pgvector |
| Databases | SQLite, PostgreSQL |
| Cloud Platform | Supabase |
| Object Storage | Supabase Storage |
| Internet Search | Tavily API |
| Video Analysis | YouTube Transcript API |
| Messaging | Telegram Bot API |
| Authentication | Google OAuth 2.0 |
| Encryption | Fernet |
| Voice Processing | Faster Whisper, Edge TTS |
| Testing | Pytest |
| Version Control | Git, GitHub |

## AI Agents

### Chat Agent
Handles general conversations and provides context-aware
responses using large language models.

### RAG Agent
Processes uploaded documents, generates vector embeddings,
retrieves relevant information, and produces grounded answers.

### Search Agent
Retrieves information from the internet using Tavily and
generates responses with source references.

### YouTube Agent
Extracts available video transcripts and generates summaries,
key concepts, and answers to user questions.

### Gmail Agent
Retrieves and searches email information using authenticated
Google API access.

### Calendar Agent
Retrieves schedules, meetings, and upcoming events from
Google Calendar.

### Memory Agent
Stores user-specific information and retrieves relevant
memories to personalize conversations.

### Supervisor Agent
Coordinates specialized agents and routes requests based
on user intent.

## Supported Document Formats

- PDF (.pdf)
- Microsoft Word (.docx)
- Text (.txt)
- CSV (.csv)
- Microsoft Excel (.xlsx)

## RAG Workflow

```mermaid
flowchart TD
    A[Upload Document] --> B[Document Validation]
    B --> C[Text Extraction]
    C --> D[Text Chunking]
    D --> E[Embedding Generation]
    E --> F[Vector Database]
    G[User Question] --> H[Query Embedding]
    H --> I[Similarity Search]
    F --> I
    I --> J[Relevant Context]
    J --> K[Large Language Model]
    K --> L[Grounded Answer]
```

## Project Structure

```text
PersonalAIAgent/
|
|-- backend/
|   |-- agents/
|   |-- database/
|   |-- integrations/
|   |-- rag/
|   |-- routes/
|   |-- services/
|   |-- tools/
|   |-- workflows/
|   |-- config.py
|   |-- main.py
|
|-- credentials/       # Local credentials (ignored)
|-- data/              # Local user data (ignored)
|-- .env.example
|-- .gitignore
|-- requirements.txt
|-- README.md
|-- test_*.py
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/PersonalAIAgent.git
cd PersonalAIAgent
```

### 2. Create a Virtual Environment

```bash
python -m venv myenv
```

Windows:

```powershell
.\myenv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source myenv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env`.

Windows:

```powershell
Copy-Item .env.example .env
```

macOS / Linux:

```bash
cp .env.example .env
```

Configure the required credentials and settings for:

- Groq API
- Tavily API
- Telegram Bot
- Supabase PostgreSQL
- Supabase Storage
- Google OAuth
- Token encryption
- Backend API authentication

Keep all credentials private.

### 5. Configure Ollama

Install Ollama for features that require local inference.

```bash
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
```

### 6. Initialize the Cloud Database

Configure the Supabase database connection, enable pgvector,
and create a private document storage bucket.

```bash
python -m backend.database.init_cloud_db
```

### 7. Start the FastAPI Backend

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

### 8. Start the Telegram Bot

Open another terminal, activate the virtual environment,
and run:

```bash
python -m backend.integrations.telegram_bot
```

Open the configured Telegram bot and send `/start`.

## Telegram Commands

| Command | Description |
|---|---|
| /start | Start the assistant |
| /help | Display available commands |
| /chat | Ask a general question |
| /search | Search the internet |
| /youtube | Analyze a YouTube video |
| /rag | Ask questions about documents |
| /documents | List uploaded documents |
| /document | View document details |
| /ragdoc | Ask about a specific document |
| /delete_document | Delete a document |
| /gmail | Retrieve Gmail information |
| /calendar | Retrieve calendar information |
| /connect | Connect a Google account |
| /disconnect | Disconnect a Google account |
| /remember | Store information in memory |
| /memories | View saved memories |
| /forget | Delete a saved memory |
| /forget_all | Delete saved memories |
| /reset | Reset conversation history |
| /privacy | View privacy information |
| /accept | Accept privacy preferences |
| /privacy_status | View consent status |
| /revoke_ai | Revoke external AI consent |
| /usage | View daily usage and storage limits |

Some commands are restricted during public-mode development.

## Example Usage

General conversation:

```text
/chat Explain artificial intelligence
```

Internet search:

```text
/search Latest developments in generative AI
```

YouTube analysis:

```text
/youtube https://youtu.be/VIDEO_ID
```

Document question answering:

```text
/rag Summarize the uploaded document
```

Personal productivity:

```text
/gmail latest
/calendar today
```

Long-term memory:

```text
/remember I am learning generative AI
/memories
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Application information |
| GET | /health | Application health status |
| POST | /chat | Process an AI request |
| POST | /upload | Upload a document |
| GET | /docs | Interactive API documentation |

Protected endpoints require the configured backend API key.

## Security and Privacy

The project implements security and privacy mechanisms,
including:

- Telegram user authorization
- Google OAuth 2.0 authentication
- Encrypted Google token storage
- User-specific conversation and memory storage
- User-scoped document retrieval
- External AI consent management
- Daily request limits
- Concurrent request controls
- Document storage quotas
- Public command access restrictions
- Environment-based secret management

Public deployment security validation is currently in progress.

## Resource Management

Default development limits:

| Resource | Daily Limit |
|---|---|
| AI Chat | 30 requests |
| Internet Search | 10 requests |
| YouTube Analysis | 5 requests |
| Document Q&A | 15 requests |
| Document Summarization | 2 requests |
| Document Upload | 3 uploads |
| Gmail | 20 requests |
| Calendar | 20 requests |

Additional configured limits:

- Maximum 10 documents per user
- Maximum 50 MB document storage per user
- Global daily LLM request limit
- Concurrent AI request controls

Limits are configurable through environment variables.
Enforcement coverage is being validated before public deployment.

## Testing

The project uses Pytest for automated testing.

Run the test suite:

```bash
python -m pytest -q
```

Recorded test milestone:

```text
34 passed in 137.69s
```

Testing covers application functionality, agent workflows,
database operations, and other implemented components.

Additional integration and public-mode security tests
are in progress.

## Current Project Status

- [x] FastAPI backend
- [x] LangGraph agent orchestration
- [x] Telegram bot integration
- [x] Local and cloud LLM integration
- [x] Document RAG implementation
- [x] Internet search implementation
- [x] YouTube analysis implementation
- [x] Gmail integration
- [x] Google Calendar integration
- [x] Persistent conversation history
- [x] Long-term memory implementation
- [x] Cloud database integration
- [x] Privacy and rate limiting implementation
- [ ] Complete public-mode integration testing
- [ ] Complete account deletion workflow
- [ ] Production security validation
- [ ] Public cloud deployment

## Limitations

- YouTube analysis depends on available video transcripts.
- External APIs are subject to provider usage limits.
- Local AI inference requires sufficient system resources.
- Long documents and transcripts have processing limits.
- Google integrations require user authorization and may
  require OAuth verification for public availability.
- Public deployment and full multi-user security validation
  are currently in progress.

## Future Enhancements

- Public cloud deployment
- Web-based chatbot interface
- WhatsApp integration
- Advanced multi-agent collaboration
- Multilingual conversational support
- Intelligent task automation
- Improved long-document processing
- Advanced monitoring and analytics

## Author

**YOUR_NAME**

Bachelor of Engineering - Artificial Intelligence
and Machine Learning



## Disclaimer

This project is developed for educational, research,
and personal productivity purposes.

The application is currently under active development
and is not yet intended for unrestricted production use.
