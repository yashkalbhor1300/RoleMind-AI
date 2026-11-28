
# RoleMind AI – Agentic AI Chatbot Platform

RoleMind AI is an intelligent AI chatbot platform powered by Large Language Models (LLMs), LangChain, and LangGraph. It combines conversational memory, tool-based reasoning, web search, and persistent chat history in one application.

## Features

- **AI Chatbot:** Powered by Groq LLM inference.
- **Agentic AI:** Uses LangGraph to coordinate AI tools.
- **Conversation Memory:** Maintains context across messages and backend restarts.
- **Calculator:** Performs mathematical calculations.
- **Date & Time:** Provides date and time information.
- **Web Search:** Retrieves information using Tavily.
- **Persistent Chat History:** Stores conversations and messages in SQLite.
- **Conversation Management:** Create, switch, and delete conversations.
- **REST API:** Backend powered by FastAPI.
- **Interactive UI:** Chat interface built with Streamlit.

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python |
| LLM | Groq – openai/gpt-oss-120b |
| AI Frameworks | LangChain, LangGraph |
| Backend | FastAPI |
| Frontend | Streamlit |
| Database | SQLite, SQLAlchemy |
| Agent Memory | LangGraph SQLite Checkpointer |
| Web Search | Tavily |

## Project Structure

```text
RoleMind-AI/
│
├── backend/
│   ├── api.py
│   ├── database.py
│   ├── chatbot.py
│   ├── langchain_chatbot.py
│   ├── langgraph_chatbot.py
│   └── langgraph_agent.py
│
├── frontend/
│   └── app.py
│
├── data/
│   ├── rolemind.db
│   └── rolemind_checkpoints.db
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/RoleMind-AI.git
cd RoleMind-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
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

Never upload your `.env` file or expose API keys.

### 5. Start the backend

```bash
uvicorn backend.api:app --reload
```

Backend:

http://127.0.0.1:8000

API Documentation:

http://127.0.0.1:8000/docs

### 6. Start the frontend

Open a second terminal:

```bash
streamlit run frontend/app.py
```

Frontend:

http://localhost:8501

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Backend health check |
| POST | `/chat` | Send a chat message |
| GET | `/conversations` | Retrieve conversations |
| GET | `/conversations/{session_id}/messages` | Retrieve conversation messages |
| DELETE | `/conversations/{session_id}` | Delete a conversation |

## Future Enhancements

- User authentication and account management
- Document upload and RAG-based question answering
- More specialized AI agents and tools
- Deployment with cloud database support
- Improved conversation export and sharing

## Author

**Yash Kalbhor**

- GitHub: https://github.com/yashkalbhor1300
- LinkedIn: https://www.linkedin.com/in/yash-kalbhor-419454297/
- Portfolio: https://yash-portfolio-phi-neon.vercel.app/

---

Developed as an Agentic AI project using Python and modern LLM technologies.
