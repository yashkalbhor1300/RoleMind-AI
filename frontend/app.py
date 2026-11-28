import os
import streamlit as st
import requests
import uuid


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="RoleMind AI",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
CHAT_ENDPOINT = f"{API_URL}/chat"
HEALTH_ENDPOINT = f"{API_URL}/health"
CONVERSATIONS_ENDPOINT = f"{API_URL}/conversations"


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

.stApp {
    background: #ffffff;
    color: #202123;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

#MainMenu, footer {
    visibility: hidden;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1050px;
    padding-top: 1.5rem;
    padding-bottom: 7rem;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #f7f7f8;
    border-right: 1px solid #ececec;
}

section[data-testid="stSidebar"] > div {
    padding: 1.2rem 0.9rem;
}

.sidebar-brand-card {
    background: linear-gradient(145deg, #ffffff, #fdfdfd);
    border: 1px solid #e8e8eb;
    border-radius: 16px;
    padding: 17px 15px;
    margin: 2px 0 20px 0;
    box-shadow: 0 3px 12px rgba(0,0,0,0.025);
}

.sidebar-brand-name {
    font-size: 23px;
    font-weight: 750;
    color: #202123;
    letter-spacing: -1px;
    line-height: 1.3;
}

.sidebar-brand-icon {
    color: #44444a;
    margin-right: 3px;
}

.sidebar-brand-tagline {
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 1.5px;
    color: #929299;
    margin-top: 7px;
}

.sidebar-section-card {
    background: #eeeeF1;
    border: 1px solid #e6e6e9;
    border-radius: 10px;
    padding: 10px 12px;
    margin-top: 22px;
    margin-bottom: 11px;
}

.sidebar-section-title {
    color: #777780;
    font-size: 10px;
    font-weight: 750;
    letter-spacing: 1.3px;
}

section[data-testid="stSidebar"] .stButton button {
    width: 100%;
    min-height: 42px;
    border: 1px solid #e8e8eb;
    background: #ffffff;
    color: #353535;
    text-align: left;
    border-radius: 11px;
    padding: 0.55rem 0.75rem;
    font-size: 0.88rem;
    font-weight: 500;
    transition: all 0.2s ease;
    box-shadow: 0 2px 5px rgba(0,0,0,0.015);
}

section[data-testid="stSidebar"] .stButton button:hover {
    background: #f0f0f2;
    border-color: #d7d7dc;
    color: #111111;
}

section[data-testid="stSidebar"] .stButton button[kind="primary"] {
    background: #202123;
    border: 1px solid #202123;
    color: #ffffff;
    font-weight: 600;
    border-radius: 12px;
    min-height: 46px;
    box-shadow: 0 3px 9px rgba(0,0,0,0.08);
}

section[data-testid="stSidebar"] .stButton button[kind="primary"]:hover {
    background: #343539;
    border-color: #343539;
    color: #ffffff;
    transform: translateY(-1px);
}

section[data-testid="stSidebar"] .stButton button[kind="primary"] p {
    color: #ffffff;
}

section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] {
    gap: 7px;
    align-items: center;
    margin-bottom: 5px;
}

section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] [data-testid="column"]:last-child .stButton button {
    min-height: 39px;
    width: 100%;
    padding: 0;
    text-align: center;
    border-radius: 10px;
    background: #f0f0f2;
    border: 1px solid #e8e8eb;
    color: #929299;
    font-size: 19px;
}

section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] [data-testid="column"]:last-child .stButton button:hover {
    background: #fff0f0;
    border-color: #f0d0d0;
    color: #d04444;
}

section[data-testid="stSidebar"] hr {
    border-color: #e5e5e8;
    margin-top: 20px;
    margin-bottom: 17px;
}

/* GENERAL BUTTONS */

.stButton button {
    border-radius: 10px;
    transition: all 0.2s ease;
}

.stButton button[kind="primary"] {
    background: #202123;
    color: white;
    border: 1px solid #202123;
}

.stButton button[kind="primary"]:hover {
    background: #343539;
    color: white;
}

/* CHAT */

[data-testid="stChatMessage"] {
    background: transparent;
    border: none;
    padding: 1rem 0.5rem;
    gap: 1rem;
}

[data-testid="stChatMessageAvatar"] {
    background: #f0f0f0;
    border-radius: 50%;
}

[data-testid="stChatInput"] {
    border: 1px solid #d9d9e3;
    border-radius: 18px;
    background: #ffffff;
    box-shadow: 0 3px 15px rgba(0,0,0,0.05);
}

[data-testid="stChatInput"]:focus-within {
    border-color: #b8b8c2;
}

[data-testid="stChatInput"] textarea {
    color: #202123;
    font-size: 0.96rem;
}

/* WELCOME */

.welcome-section {
    text-align: center;
    padding-top: 8vh;
    padding-bottom: 30px;
}

.welcome-logo {
    font-size: 42px;
    color: #202123;
    margin-bottom: 15px;
}

.welcome-title {
    font-size: 34px;
    font-weight: 650;
    color: #202123;
    letter-spacing: -1.4px;
    margin-bottom: 12px;
}

.welcome-subtitle {
    font-size: 15px;
    color: #777777;
    line-height: 1.7;
}

/* FEATURE CARDS */

.feature-card {
    background: #ffffff;
    border: 1px solid #e8e8e8;
    border-radius: 15px;
    padding: 20px;
    min-height: 135px;
    transition: all 0.2s ease;
}

.feature-card:hover {
    border-color: #c8c8c8;
    box-shadow: 0 5px 18px rgba(0,0,0,0.04);
}

.feature-icon {
    font-size: 22px;
    margin-bottom: 12px;
}

.feature-title {
    color: #202123;
    font-size: 15px;
    font-weight: 600;
    margin-bottom: 5px;
}

.feature-description {
    color: #777777;
    font-size: 13px;
    line-height: 1.5;
}

.sidebar-label {
    color: #999999;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.2px;
    margin-top: 25px;
    margin-bottom: 10px;
}

.status-online {
    color: #168653;
    font-size: 12px;
    font-weight: 600;
}

.status-offline {
    color: #d04444;
    font-size: 12px;
    font-weight: 600;
}

.app-footer {
    text-align: center;
    color: #999999;
    font-size: 11px;
    padding: 20px 0;
    line-height: 1.8;
}

hr {
    border-color: #e9e9e9;
}

@media (max-width: 768px) {
    .block-container {
        padding: 1rem 1rem 6rem 1rem;
    }

    .welcome-title {
        font-size: 27px;
    }

    .welcome-section {
        padding-top: 5vh;
    }

    .feature-card {
        min-height: 120px;
    }
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# HTML HELPER
# ==================================================

def render_html(content):
    st.html(content)


# ==================================================
# API FUNCTIONS
# ==================================================

def check_backend():

    try:
        response = requests.get(
            HEALTH_ENDPOINT,
            timeout=3
        )

        return response.status_code == 200

    except requests.RequestException:
        return False


def fetch_conversations():

    try:
        response = requests.get(
            CONVERSATIONS_ENDPOINT,
            timeout=10
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        st.warning(
            f"Could not load saved conversations: {error}"
        )
        return None


def fetch_messages(chat_id):

    try:
        response = requests.get(
            f"{CONVERSATIONS_ENDPOINT}/{chat_id}/messages",
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        return data.get("messages", [])

    except requests.RequestException as error:
        st.error(f"Could not load conversation messages: {error}")
        return None


def delete_saved_conversation(chat_id):

    try:
        response = requests.delete(
            f"{CONVERSATIONS_ENDPOINT}/{chat_id}",
            timeout=10
        )

        response.raise_for_status()

        return True

    except requests.RequestException as error:
        st.error(f"Could not delete conversation: {error}")
        return False


# ==================================================
# LOAD CONVERSATIONS FROM SQLITE
# ==================================================

def initialize_chats():

    saved_conversations = fetch_conversations()

    chats = {}

    if saved_conversations:

        for conversation in saved_conversations:

            chat_id = conversation["id"]

            chats[chat_id] = {
                "title": conversation["title"],
                "messages": []
            }

    if chats:

        # API returns conversations newest first
        active_chat = next(iter(chats))

    else:

        active_chat = str(uuid.uuid4())

        chats[active_chat] = {
            "title": "New conversation",
            "messages": []
        }

    st.session_state.chats = chats
    st.session_state.active_chat = active_chat

    # Restore the most recent conversation
    if chats and saved_conversations:

        messages = fetch_messages(active_chat)

        if messages is not None:

            st.session_state.chats[active_chat]["messages"] = [
                {
                    "role": message["role"],
                    "content": message["content"]
                }
                for message in messages
            ]


if "chats" not in st.session_state:
    initialize_chats()

if "active_chat" not in st.session_state:
    st.session_state.active_chat = next(
        iter(st.session_state.chats)
    )

if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None


# ==================================================
# CHAT MANAGEMENT
# ==================================================

def create_new_chat():

    chat_id = str(uuid.uuid4())

    st.session_state.chats[chat_id] = {
        "title": "New conversation",
        "messages": []
    }

    st.session_state.active_chat = chat_id
    st.session_state.pending_prompt = None


def select_chat(chat_id):

    if chat_id not in st.session_state.chats:
        return

    st.session_state.active_chat = chat_id

    # Load messages from SQLite when selecting a saved chat
    messages = fetch_messages(chat_id)

    if messages is not None:

        st.session_state.chats[chat_id]["messages"] = [
            {
                "role": message["role"],
                "content": message["content"]
            }
            for message in messages
        ]


def delete_chat(chat_id):

    if chat_id not in st.session_state.chats:
        return

    chat = st.session_state.chats[chat_id]

    # Delete from backend if it has already been saved
    if chat["messages"]:

        if not delete_saved_conversation(chat_id):
            return

    del st.session_state.chats[chat_id]

    if not st.session_state.chats:
        create_new_chat()

    elif st.session_state.active_chat == chat_id:
        st.session_state.active_chat = next(
            iter(st.session_state.chats)
        )


def get_active_chat():

    chat_id = st.session_state.active_chat

    if chat_id not in st.session_state.chats:
        create_new_chat()
        chat_id = st.session_state.active_chat

    return st.session_state.chats[chat_id]


# ==================================================
# SEND MESSAGE TO FASTAPI
# ==================================================

def send_message(user_message):

    user_message = user_message.strip()

    if not user_message:
        return

    chat = get_active_chat()
    chat_id = st.session_state.active_chat

    chat["messages"].append({
        "role": "user",
        "content": user_message
    })

    if chat["title"] == "New conversation":

        chat["title"] = user_message[:32]

        if len(user_message) > 32:
            chat["title"] += "..."

    try:

        response = requests.post(
            CHAT_ENDPOINT,
            json={
                "message": user_message,
                "session_id": chat_id
            },
            timeout=120
        )

        response.raise_for_status()

        data = response.json()

        assistant_message = data.get(
            "response",
            "I couldn't generate a response."
        )

        chat["messages"].append({
            "role": "assistant",
            "content": assistant_message
        })

    except requests.exceptions.Timeout:

        chat["messages"].append({
            "role": "assistant",
            "content": "The request timed out. Please try again."
        })

    except requests.exceptions.ConnectionError:

        chat["messages"].append({
            "role": "assistant",
            "content": (
                "Backend connection failed. "
                "Please make sure FastAPI is running."
            )
        })

    except requests.exceptions.HTTPError as error:

        error_message = "The AI service returned an error."

        if error.response is not None:
            try:
                detail = error.response.json().get("detail")
                if detail:
                    error_message = str(detail)
            except ValueError:
                pass

        chat["messages"].append({
            "role": "assistant",
            "content": error_message
        })

    except requests.exceptions.RequestException:

        chat["messages"].append({
            "role": "assistant",
            "content": "Something went wrong. Please try again."
        })


# ==================================================
# PROCESS STARTER PROMPTS
# ==================================================

if st.session_state.pending_prompt:

    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

    send_message(prompt)


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    render_html("""
    <div class="sidebar-brand-card">
        <div class="sidebar-brand-name">
            <span class="sidebar-brand-icon">◈</span> RoleMind AI
        </div>
        <div class="sidebar-brand-tagline">
            YOUR INTELLIGENT WORKSPACE
        </div>
    </div>
    """)

    if st.button(
        "＋  New chat",
        use_container_width=True,
        type="primary",
        key="new_chat"
    ):
        create_new_chat()
        st.rerun()

    render_html("""
    <div class="sidebar-section-card">
        <div class="sidebar-section-title">
            YOUR CHATS
        </div>
    </div>
    """)

    chat_items = list(st.session_state.chats.items())

    for chat_id, chat_data in reversed(chat_items):

        col1, col2 = st.columns([5, 1])

        with col1:

            is_active = (
                chat_id == st.session_state.active_chat
            )

            label = (
                "●  " if is_active else "   "
            ) + chat_data["title"]

            if st.button(
                label,
                key=f"select_{chat_id}",
                use_container_width=True,
                type="primary" if is_active else "secondary"
            ):
                select_chat(chat_id)
                st.rerun()

        with col2:

            if st.button(
                "×",
                key=f"delete_{chat_id}",
                help="Delete conversation"
            ):
                delete_chat(chat_id)
                st.rerun()

    st.markdown("---")

    render_html("""
    <div class="sidebar-label">AI CAPABILITIES</div>
    <div style="
        font-size: 13px;
        line-height: 2.5;
        color: #555555;">
        🧮 &nbsp; Calculator<br>
        🕒 &nbsp; Date &amp; Time<br>
        🌐 &nbsp; Web Search<br>
        🧠 &nbsp; Conversation Memory
    </div>
    """)

    st.markdown("---")

    backend_online = check_backend()

    if backend_online:

        render_html("""
        <div class="status-online">
            ● Backend connected
        </div>
        """)

    else:

        render_html("""
        <div class="status-offline">
            ● Backend offline
        </div>
        """)

    render_html("""
    <div style="
        color: #999999;
        font-size: 11px;
        line-height: 1.8;
        margin-top: 8px;">
        Powered by Groq<br>
        LangChain · LangGraph · FastAPI · SQLite
    </div>
    """)


# ==================================================
# MAIN WORKSPACE
# ==================================================

chat = get_active_chat()

top_col1, top_col2 = st.columns([5, 1])

with top_col1:

    render_html("""
    <div style="
        font-size: 13px;
        color: #999999;
        font-weight: 600;
        letter-spacing: 0.4px;
        padding-top: 7px;">
        ROLE MIND AI
    </div>
    """)

with top_col2:

    render_html("""
    <div style="
        text-align: right;
        color: #999999;
        font-size: 12px;">
        GPT Workspace
    </div>
    """)

st.divider()


# ==================================================
# WELCOME SCREEN
# ==================================================

if not chat["messages"]:

    render_html("""
    <div class="welcome-section">
        <div class="welcome-logo">◈</div>
        <div class="welcome-title">
            What can I help you with?
        </div>
        <div class="welcome-subtitle">
            Your intelligent assistant for thinking,
            researching and getting things done.
            <br>
            Ask anything to get started.
        </div>
    </div>
    """)

    st.write("")

    feature1, feature2, feature3 = st.columns(3)

    with feature1:

        render_html("""
        <div class="feature-card">
            <div class="feature-icon">🧮</div>
            <div class="feature-title">Smart calculations</div>
            <div class="feature-description">
                Solve mathematical problems with the
                built-in calculator tool.
            </div>
        </div>
        """)

    with feature2:

        render_html("""
        <div class="feature-card">
            <div class="feature-icon">🌐</div>
            <div class="feature-title">Web research</div>
            <div class="feature-description">
                Search the web and get useful,
                source-backed information.
            </div>
        </div>
        """)

    with feature3:

        render_html("""
        <div class="feature-card">
            <div class="feature-icon">🧠</div>
            <div class="feature-title">AI memory</div>
            <div class="feature-description">
                Continue conversations with
                context-aware AI assistance.
            </div>
        </div>
        """)

    st.write("")
    st.write("")

    render_html("""
    <div style="
        font-size: 13px;
        font-weight: 600;
        color: #777777;
        margin-bottom: 10px;">
        Try asking
    </div>
    """)

    prompt1, prompt2 = st.columns(2)

    with prompt1:

        if st.button(
            "🧮  Calculate 250 × 48",
            use_container_width=True
        ):
            st.session_state.pending_prompt = (
                "Calculate 250 multiplied by 48."
            )
            st.rerun()

        if st.button(
            "🌐  Research artificial intelligence",
            use_container_width=True
        ):
            st.session_state.pending_prompt = (
                "Search the web and explain the latest "
                "developments in artificial intelligence."
            )
            st.rerun()

    with prompt2:

        if st.button(
            "🕒  What is today's date?",
            use_container_width=True
        ):
            st.session_state.pending_prompt = (
                "What is today's date and current time in India?"
            )
            st.rerun()

        if st.button(
            "💡  Give me project ideas",
            use_container_width=True
        ):
            st.session_state.pending_prompt = (
                "Suggest five practical AI and machine "
                "learning project ideas for a computer "
                "science student."
            )
            st.rerun()


# ==================================================
# CHAT HISTORY
# ==================================================

else:

    for message in chat["messages"]:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])


# ==================================================
# CHAT INPUT
# ==================================================

user_prompt = st.chat_input("Message RoleMind AI...")

if user_prompt:

    st.session_state.pending_prompt = user_prompt
    st.rerun()


# ==================================================
# FOOTER
# ==================================================

render_html("""
<div class="app-footer">
    RoleMind AI can make mistakes. Verify important information.
    <br>
    Built with Python · LangGraph · Groq · FastAPI · SQLite
</div>
""")
