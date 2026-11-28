
import os
import ast
import operator

from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch

from langchain_core.tools import tool
from langchain_core.messages import SystemMessage

from langchain_core.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder
)

from langchain_core.runnables.history import (
    RunnableWithMessageHistory
)

from langchain_core.chat_history import (
    InMemoryChatMessageHistory
)


# ==========================================
# STEP 1: LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env file.")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY not found in .env file.")


# ==========================================
# STEP 2: INITIALIZE GROQ MODEL
# ==========================================

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0,
    max_retries=1,
    max_tokens=700
)


# ==========================================
# STEP 3: CREATE CALCULATOR TOOL
# ==========================================

operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg
}


def safe_calculate(expression):

    def evaluate(node):

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in operators:

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Exponent is too large.")

            return operators[type(node.op)](left, right)

        if isinstance(node, ast.UnaryOp) and type(node.op) in operators:
            return operators[type(node.op)](evaluate(node.operand))

        raise ValueError("Unsupported mathematical expression.")

    if len(expression) > 200:
        raise ValueError("Expression is too long.")

    parsed = ast.parse(expression, mode="eval")

    return evaluate(parsed.body)


@tool
def calculator(expression: str) -> str:
    """
    Calculate mathematical expressions.

    Supports addition, subtraction, multiplication,
    division, powers and percentages.
    """

    try:
        return str(safe_calculate(expression))

    except Exception as error:
        return f"Calculation error: {error}"


# ==========================================
# STEP 4: CREATE DATE AND TIME TOOL
# ==========================================

@tool
def get_current_datetime() -> str:
    """
    Get the current date, time and day in India.

    Use for questions about today's date,
    current time or day of the week.
    """

    india_time = datetime.now(
        ZoneInfo("Asia/Kolkata")
    )

    return india_time.strftime(
        "Date: %d %B %Y\n"
        "Day: %A\n"
        "Time: %I:%M:%S %p\n"
        "Timezone: India Standard Time (IST)"
    )


# ==========================================
# STEP 5: INITIALIZE TAVILY SEARCH
# ==========================================

tavily_client = TavilySearch(
    max_results=3,
    topic="general",
    search_depth="basic"
)


# ==========================================
# STEP 6: CREATE WEB SEARCH TOOL
# ==========================================

@tool
def web_search(query: str) -> str:
    """
    Search the internet for current information.

    Use for recent news, technology updates,
    programming information, companies and research.
    """

    try:

        response = tavily_client.invoke({
            "query": query
        })

        results = response.get("results", [])

        if not results:
            return "No relevant search results found."

        formatted_results = []

        for index, result in enumerate(results[:3], start=1):

            title = result.get("title", "No title")
            url = result.get("url", "No URL")
            content = result.get("content", "")[:400]

            formatted_results.append(
                f"""
                Result {index}
                Title: {title}
                URL: {url}
                Information: {content}
                """
            )

        return "\n".join(formatted_results)

    except Exception as error:
        return f"Web search failed: {error}"


# ==========================================
# STEP 7: REGISTER TOOLS WITH GROQ
# ==========================================

tools = [
    calculator,
    get_current_datetime,
    web_search
]

llm_with_tools = llm.bind_tools(tools)


# ==========================================
# STEP 8: DEFINE SYSTEM PROMPT
# ==========================================

system_message = SystemMessage(
    content="""
    You are RoleMind AI, an intelligent AI assistant.

    YOUR RESPONSIBILITIES:

    1. Answer questions accurately.
    2. Explain programming concepts simply.
    3. Help users with Python and technology.
    4. Remember recent conversation context.
    5. Use calculator for mathematical calculations.
    6. Use get_current_datetime for current date
       and time questions in India.
    7. Use web_search for current internet information.

    WEB SEARCH RULES:

    - Use actual search results.
    - Never invent news, dates or statistics.
    - Do not claim information is recent unless
      search results support its publication date.
    - Include source titles and actual URLs.
    - Clearly mention when information is unavailable.
    - Prefer three useful sources.

    Keep answers clear, accurate and concise.
    """
)


# ==========================================
# STEP 9: CREATE CHAT PROMPT
# ==========================================

prompt = ChatPromptTemplate.from_messages(
    [
        system_message,
        MessagesPlaceholder(variable_name="history"),
        ("human", "{input}")
    ]
)


# ==========================================
# STEP 10: CREATE LANGCHAIN CHAIN
# ==========================================

chain = prompt | llm_with_tools


# ==========================================
# STEP 11: CREATE CONVERSATION HISTORY
# ==========================================

store = {}

MAX_HISTORY_MESSAGES = 8


def get_session_history(session_id):

    if session_id not in store:

        store[session_id] = InMemoryChatMessageHistory()

    return store[session_id]


# ==========================================
# STEP 12: LIMIT CONVERSATION CONTEXT
# ==========================================

def limited_history(session_id):

    history = get_session_history(session_id)

    return {
        "history": history.messages[-MAX_HISTORY_MESSAGES:]
    }


# ==========================================
# STEP 13: CREATE CHAT FUNCTION
# ==========================================

def get_ai_response(user_message, session_id):

    history = get_session_history(session_id)

    # Keep only the latest eight messages
    recent_history = history.messages[-MAX_HISTORY_MESSAGES:]

    response = chain.invoke(
        {
            "input": user_message,
            "history": recent_history
        }
    )

    # Save the new conversation messages
    history.add_user_message(user_message)
    history.add_message(response)

    # Keep stored history limited as well
    history.messages = history.messages[-MAX_HISTORY_MESSAGES:]

    return response.content


# ==========================================
# STEP 14: RUN CHATBOT
# ==========================================

if __name__ == "__main__":

    session_number = 1
    session_id = f"yash_langchain_{session_number}"

    print("\n========================================")
    print("             ROLE MIND AI")
    print("========================================")
    print("LangChain Chatbot with 3 tools is ready!")
    print("----------------------------------------")
    print("1. Calculator")
    print("2. Date and Time")
    print("3. Tavily Web Search")
    print("----------------------------------------")
    print("Type 'exit' to stop.")
    print("Type 'clear' to reset conversation.")
    print("========================================\n")

    while True:

        try:

            user_input = input("You: ").strip()

            if user_input.lower() == "exit":

                print("\nRoleMind AI: Goodbye!")
                break

            if user_input.lower() == "clear":

                session_number += 1
                session_id = f"yash_langchain_{session_number}"

                print(
                    "\nRoleMind AI: Conversation memory cleared!\n"
                )

                continue

            if not user_input:
                continue

            answer = get_ai_response(
                user_input,
                session_id
            )

            print("\nRoleMind AI:", answer, "\n")

        except KeyboardInterrupt:

            print("\n\nRoleMind AI: Chatbot stopped.")
            break

        except Exception as error:

            error_message = str(error)

            if "429" in error_message or "413" in error_message:

                print(
                    "\nRoleMind AI: Groq rate limit reached. "
                    "Please wait before trying again.\n"
                )

            else:

                print(
                    "\nRoleMind AI Error:",
                    error,
                    "\n"
                )
