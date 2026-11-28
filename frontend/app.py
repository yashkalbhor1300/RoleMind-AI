
import os
import uuid
import requests
import streamlit as st

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="RoleMind AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# BACKEND CONFIGURATION
# --------------------------------------------------

try:
    API_URL = st.secrets["API_URL"]
except (KeyError, FileNotFoundError):
    API_URL = os.getenv(
        "API_URL",
        "http://127.0.0.1:8000"
    )

API_URL = API_URL.rstrip("/")

REQUEST_TIMEOUT = 120

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown(
    """
    <style>
    .stApp {
        background-color: #f7f8fc;
    }

    [data-testid="stSidebar"] {
        background-color: #ffffff;
        border-right: 1px solid #e5e7eb;
    }

    .brand {
        font-size: 28px;
        font-weight: 800;
        color: #4f46e5;
        margin-bottom: 0;
    }

    .subtitle {
        color: #64748b;
        font-size: 14px;
    }

    .welcome-title {
        font-size: 36px;
        font-weight: 800;
        color: #1e293b;
        text-align: center;
    }

    .welcome-text {
        color: #64748b;
        text-align: center;
        font-size: 16px;
    }

    .feature-card {
        background: white;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #e5e7eb;
        min-height: 135px;
    }

    .feature-card h4 {
        color: #3730a3;
        margin-bottom: 8px;
    }

    .feature-card p {
        color: #64748b;
        font-size: 14px;
    }

    .footer {
        text-align: center;
        color: #94a3b8;
        font-size: 12px;
        padding: 20px;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversations" not in st.session_state:
    st.session_state.conversations = []

if "backend_available" not in st.session_state:
    st.session_state.backend_available = False

# --------------------------------------------------
# API FUNCTIONS
# --------------------------------------------------

def check_backend():
    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=15
        )
        return response.status_code == 200
    except requests.RequestException:
        return False


def get_conversations():
    try:
        response = requests.get(
            f"{API_URL}/conversations",
            timeout=REQUEST_TIMEOUT
        )

        if response.status_code == 200:
            data = response.json()

            if isinstance(data, list):
                return data

            # Supports APIs that return a wrapped list.
            if isinstance(data, dict):
                return data.get("conversations", [])

        return []

    except requests.RequestException:
        return []


def get_messages(session_id):
    try:
        response = requests.get(
            f"{API_URL}/conversations/{session_id}/messages",
            timeout=REQUEST_TIMEOUT
        )

        if response.status_code == 200:
            data = response.json()

            if isinstance(data, list):
                return data

            # Supports APIs that return a wrapped list.
            if isinstance(data, dict):
                return data.get("messages", [])

        return []

    except requests.RequestException:
        return []


def send_message(session_id, message):
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={
                "session_id": session_id,
                "message": message
            },
            timeout=REQUEST_TIMEOUT
        )

        if response.status_code == 200:
            return response.json()

        st.error(
            f"Backend error: {response.status_code} - "
            f"{response.text[:500]}"
        )
        return None

    except requests.Timeout:
        st.error(
            "The request timed out. The backend may be starting up. "
            "Please try again."
        )
        return None

    except requests.RequestException as error:
        st.error(f"Could not connect to backend: {error}")
        return None


def delete_conversation(session_id):
    try:
        response = requests.delete(
            f"{API_URL}/conversations/{session_id}",
            timeout=REQUEST_TIMEOUT
        )

        return response.status_code in (200, 204)

    except requests.RequestException:
        return False


# --------------------------------------------------
# BACKEND STATUS
# --------------------------------------------------

st.session_state.backend_available = check_backend()

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        '<p class="brand">🤖 RoleMind AI</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Your Agentic AI Assistant</p>',
        unsafe_allow_html=True
    )

    st.divider()

    if st.session_state.backend_available:
        st.success("● Backend Connected")
    else:
        st.error("● Backend Disconnected")

    if st.button(
        "↻ Check Backend",
        use_container_width=True
    ):
        st.session_state.backend_available = check_backend()
        st.rerun()

    if st.button(
        "＋ New Chat",
        use_container_width=True
    ):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.markdown("### Recent Conversations")

    if st.button(
        "↻ Refresh History",
        use_container_width=True
    ):
        st.session_state.conversations = get_conversations()

    conversations = get_conversations()
    st.session_state.conversations = conversations

    if conversations:

        for conversation in conversations:

            conversation_id = (
                conversation.get("session_id")
                or conversation.get("id")
            )

            if not conversation_id:
                continue

            title = (
                conversation.get("title")
                or conversation.get("first_message")
                or "New Conversation"
            )

            col1, col2 = st.columns([5, 1])

            with col1:
                if st.button(
                    str(title)[:35],
                    key=f"chat_{conversation_id}",
                    use_container_width=True
                ):
                    st.session_state.session_id = str(
                        conversation_id
                    )

                    st.session_state.messages = get_messages(
                        conversation_id
                    )

                    st.rerun()

            with col2:
                if st.button(
                    "🗑️",
                    key=f"delete_{conversation_id}"
                ):
                    if delete_conversation(conversation_id):

                        if (
                            st.session_state.session_id
                            == conversation_id
                        ):
                            st.session_state.session_id = str(
                                uuid.uuid4()
                            )
                            st.session_state.messages = []

                        st.success("Conversation deleted.")
                        st.rerun()

                    else:
                        st.error(
                            "Could not delete conversation."
                        )

    else:
        st.caption("No previous conversations yet.")

    st.divider()

    st.markdown("### AI Capabilities")

    st.caption("🧮 Calculator")
    st.caption("🕒 Date & Time")
    st.caption("🌐 Web Search")
    st.caption("🧠 Conversation Memory")

    st.divider()

    st.markdown("### About")

    st.caption(
        "RoleMind AI is an agentic chatbot platform "
        "powered by LangGraph, Groq and FastAPI."
    )

# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

st.markdown(
    '<p class="welcome-title">RoleMind AI</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="welcome-text">'
    'Your intelligent assistant for conversations, '
    'calculations and web research.'
    '</p>',
    unsafe_allow_html=True
)

st.write("")

# --------------------------------------------------
# WELCOME SCREEN
# --------------------------------------------------

if not st.session_state.messages:

    st.markdown(
        """
        <div style="text-align:center; padding: 20px;">
            <h2>How can I help you today?</h2>
            <p style="color:#64748b;">
                Ask a question and let RoleMind AI assist you.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="feature-card">
                <h4>🧠 AI Conversations</h4>
                <p>Chat with an intelligent AI assistant
                that remembers your conversation.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            """
            <div class="feature-card">
                <h4>🧮 Calculator</h4>
                <p>Perform mathematical calculations
                using an integrated agent tool.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            """
            <div class="feature-card">
                <h4>🌐 Web Search</h4>
                <p>Search the web for useful and
                up-to-date information.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.write("")
    st.markdown("### Try asking")

    suggestions = [
        "What is artificial intelligence?",
        "Calculate 250 multiplied by 48",
        "Search for the latest Python updates"
    ]

    suggestion_cols = st.columns(3)

    for index, suggestion in enumerate(suggestions):
        with suggestion_cols[index]:
            if st.button(
                suggestion,
                use_container_width=True
            ):
                st.session_state.pending_prompt = suggestion
                st.rerun()

# --------------------------------------------------
# DISPLAY CHAT HISTORY
# --------------------------------------------------

for message in st.session_state.messages:

    role = message.get("role", "user")

    content = (
        message.get("content")
        or message.get("message")
        or ""
    )

    if role not in ["user", "assistant"]:
        continue

    with st.chat_message(role):
        st.markdown(content)

# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

prompt = st.chat_input("Message RoleMind AI...")

if "pending_prompt" in st.session_state:
    prompt = st.session_state.pop("pending_prompt")

if prompt:

    if not st.session_state.backend_available:

        st.error(
            "Backend is not available. "
            "Please check the backend connection and try again."
        )

    else:

        st.session_state.messages.append({
            "role": "user",
            "content": prompt
        })

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):

            with st.spinner(
                "RoleMind AI is thinking..."
            ):

                result = send_message(
                    st.session_state.session_id,
                    prompt
                )

                if result:

                    answer = (
                        result.get("response")
                        or result.get("answer")
                        or result.get("message")
                        or "I could not generate a response."
                    )

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                else:
                    st.warning(
                        "No response received. Please try again."
                    )

        st.rerun()

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown(
    """
    <div class="footer">
        Built with Python, Streamlit, LangGraph, Groq and FastAPI
        <br>
        RoleMind AI © 2026
    </div>
    """,
    unsafe_allow_html=True
)
