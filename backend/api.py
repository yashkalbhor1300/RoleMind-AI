
from datetime import datetime

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict

from backend.langgraph_agent import (
    get_ai_response,
    delete_agent_memory
)

from backend.database import (
    SessionLocal,
    Conversation,
    Message
)


# ==================================================
# STEP 1: CREATE FASTAPI APPLICATION
# ==================================================

app = FastAPI(
    title="RoleMind AI API",
    description="AI Chatbot API powered by LangGraph, Groq, Tavily and SQLite",
    version="2.2.0"
)


# ==================================================
# STEP 2: REQUEST MODEL
# ==================================================

class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=4000
    )

    session_id: str = Field(
        default="default",
        min_length=1,
        max_length=100
    )


# ==================================================
# STEP 3: RESPONSE MODELS
# ==================================================

class ChatResponse(BaseModel):

    response: str
    session_id: str


class ConversationResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    created_at: datetime
    updated_at: datetime


class MessageResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    conversation_id: str
    role: str
    content: str
    created_at: datetime


class ConversationMessagesResponse(BaseModel):

    session_id: str
    messages: list[MessageResponse]


# ==================================================
# STEP 4: HOME ENDPOINT
# ==================================================

@app.get("/")
def home():

    return {
        "message": "Welcome to RoleMind AI API",
        "status": "running",
        "version": "2.2.0"
    }


# ==================================================
# STEP 5: HEALTH CHECK ENDPOINT
# ==================================================

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "app": "RoleMind AI",
        "backend": "FastAPI",
        "ai_engine": "LangGraph + Groq",
        "tools": [
            "Calculator",
            "Date and Time",
            "Tavily Web Search"
        ],
        "database": "SQLite"
    }


# ==================================================
# STEP 6: CHAT ENDPOINT
# ==================================================

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    message_text = request.message.strip()
    session_id = request.session_id.strip()

    if not message_text:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    if not session_id:
        raise HTTPException(
            status_code=400,
            detail="Session ID cannot be empty."
        )

    db = SessionLocal()

    try:

        # Find existing conversation
        conversation = (
            db.query(Conversation)
            .filter(Conversation.id == session_id)
            .first()
        )

        # Create a new conversation if not found
        if conversation is None:

            title = (
                message_text[:32] + "..."
                if len(message_text) > 32
                else message_text
            )

            conversation = Conversation(
                id=session_id,
                title=title
            )

            db.add(conversation)
            db.commit()
            db.refresh(conversation)

        # Save user message
        user_message = Message(
            conversation_id=session_id,
            role="user",
            content=message_text
        )

        db.add(user_message)

        conversation.updated_at = datetime.utcnow()

        db.commit()

        # Generate AI response
        ai_response = get_ai_response(
            message_text,
            session_id
        )

        # Save assistant response
        assistant_message = Message(
            conversation_id=session_id,
            role="assistant",
            content=ai_response
        )

        db.add(assistant_message)

        conversation.updated_at = datetime.utcnow()

        db.commit()

        return ChatResponse(
            response=ai_response,
            session_id=session_id
        )

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=503,
            detail=f"AI service error: {str(e)}"
        )

    finally:
        db.close()


# ==================================================
# STEP 7: GET ALL CONVERSATIONS
# ==================================================

@app.get(
    "/conversations",
    response_model=list[ConversationResponse]
)
def get_conversations():

    db = SessionLocal()

    try:

        conversations = (
            db.query(Conversation)
            .order_by(Conversation.updated_at.desc())
            .all()
        )

        return conversations

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve conversations: {str(e)}"
        )

    finally:
        db.close()


# ==================================================
# STEP 8: GET CONVERSATION MESSAGES
# ==================================================

@app.get(
    "/conversations/{session_id}/messages",
    response_model=ConversationMessagesResponse
)
def get_conversation_messages(session_id: str):

    db = SessionLocal()

    try:

        conversation = (
            db.query(Conversation)
            .filter(Conversation.id == session_id)
            .first()
        )

        if conversation is None:

            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )

        messages = (
            db.query(Message)
            .filter(Message.conversation_id == session_id)
            .order_by(
                Message.created_at.asc(),
                Message.id.asc()
            )
            .all()
        )

        return ConversationMessagesResponse(
            session_id=session_id,
            messages=messages
        )

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve messages: {str(e)}"
        )

    finally:
        db.close()


# ==================================================
# STEP 9: DELETE CONVERSATION
# ==================================================

@app.delete("/conversations/{session_id}")
def delete_conversation(session_id: str):

    db = SessionLocal()

    try:

        conversation = (
            db.query(Conversation)
            .filter(Conversation.id == session_id)
            .first()
        )

        if conversation is None:

            raise HTTPException(
                status_code=404,
                detail="Conversation not found."
            )

        # Delete conversation and its messages
        db.delete(conversation)
        db.commit()

        # Delete LangGraph persistent memory
        delete_agent_memory(session_id)

        return {
            "message": "Conversation deleted successfully.",
            "session_id": session_id
        }

    except HTTPException:
        raise

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Unable to delete conversation: {str(e)}"
        )

    finally:
        db.close()


# ==================================================
# STEP 10: RUN APPLICATION
# ==================================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "backend.api:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
