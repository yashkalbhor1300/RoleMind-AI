# RoleMind AI – Agentic AI Chatbot Platform

An AI-powered agentic chatbot built with Python, LangGraph, Groq LLMs, and Tavily. RoleMind AI can answer questions, perform calculations, retrieve current date and time, search the web, and maintain conversation memory across sessions.

## Application Preview

### Home Screen
![RoleMind AI Home](screenshots/home.png)

### Chat Interface
![RoleMind AI Chat](screenshots/chat.png)

### Features
![RoleMind AI Features](screenshots/features.png)

### API Documentation
![RoleMind AI API Docs](screenshots/api-docs.png)

## Features

- **LLM-powered conversations:** Uses Groq-hosted language models for intelligent responses.
- **Agentic workflow:** Uses LangGraph to manage the agent's reasoning and tool execution.
- **Persistent memory:** Maintains conversation context using LangGraph's SQLite checkpointer.
- **Calculator tool:** Performs mathematical calculations.
- **Date and time tool:** Retrieves the current date and time in the Asia/Kolkata timezone.
- **Web search:** Uses Tavily to retrieve relevant information from the web.
- **FastAPI backend:** Provides REST API endpoints for chatbot interactions and conversation management.
- **Streamlit frontend:** Provides a simple interactive chat interface.
- **Conversation history:** Stores conversations and messages using SQLite and SQLAlchemy.
- **Conversation management:** Supports creating, switching between, and deleting conversations.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| LLM | Groq |
| AI Frameworks | LangChain, LangGraph |
| Web Search | Tavily |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | SQLite, SQLAlchemy |
| Memory | LangGraph SQLite Checkpointer |
| API Documentation | Swagger UI |

## Project Structure

```text
RoleMind-AI/
├── backend/
│   ├── api.py
│   ├── database.py
│   ├── chatbot.py
│   ├── langchain_chatbot.py
│   ├── langgraph_chatbot.py
│   └── langgraph_agent.py
├── frontend/
│   └── app.py
├── data/
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/yashkalbhor1300/RoleMind-AI.git
cd RoleMind-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Get API keys from:

- Groq: https://console.groq.com/keys
- Tavily: https://app.tavily.com/

**Important:** Never commit your `.env` file or share your API keys publicly.

### 5. Run the backend

Open a terminal in the project root:

```bash
uvicorn backend.api:app --reload
```

Backend: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 6. Run the frontend

Open a second terminal, activate the virtual environment, and run:

```bash
streamlit run frontend/app.py
```

Frontend: http://localhost:8501

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Root endpoint |
| GET | `/health` | Backend health check |
| POST | `/chat` | Send a message to the AI agent |
| GET | `/conversations` | Retrieve conversation history |
| GET | `/conversations/{session_id}/messages` | Retrieve messages |
| DELETE | `/conversations/{session_id}` | Delete a conversation |

## Future Enhancements

- User authentication and account management
- Support for additional tools and agent workflows
- Improved response streaming
- Deployment and production monitoring

## Author

**Yash Kalbhor**

- GitHub: https://github.com/yashkalbhor1300
- LinkedIn: https://www.linkedin.com/in/yash-kalbhor-419454297/
- Portfolio: https://yash-portfolio-phi-neon.vercel.app/

---

*Developed as a practical project exploring Agentic AI, LLM integration, tool calling, persistent memory, and full-stack AI application development.*