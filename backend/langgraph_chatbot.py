
import os
import ast
import operator

from datetime import datetime
from zoneinfo import ZoneInfo
from typing import TypedDict, Annotated

from dotenv import load_dotenv

from langchain_core.messages import (
    BaseMessage,
    SystemMessage,
    HumanMessage,
    AIMessage
)

from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_tavily import TavilySearch

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import InMemorySaver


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
# STEP 7: REGISTER TOOLS
# ==========================================

tools = [
    calculator,
    get_current_datetime,
    web_search
]


# ==========================================
# STEP 8: DEFINE CHATBOT STATE
# ==========================================

class ChatState(TypedDict):

    messages: Annotated[
        list[BaseMessage],
        add_messages
    ]


# ==========================================
# STEP 9: DEFINE CHATBOT NODE
# ==========================================

def chatbot_node(state: ChatState):

    system_message = SystemMessage(
        content="""
        You are RoleMind AI, an intelligent AI assistant.

        Your responsibilities:

        1. Answer questions accurately.
        2. Explain programming concepts simply.
        3. Help users with Python and technology.
        4. Remember recent conversation context.
        5. Be clear and concise.

        This chatbot uses a basic LangGraph conversation
        workflow. It does not execute external tools
        automatically in this version.

        Do not claim to have performed a live web search,
        calculator operation or real-time date lookup.

        Be friendly, clear and structured.
        """
    )

    # Keep only recent conversation messages
    recent_messages = state["messages"][-8:]

    messages = [
        system_message
    ] + recent_messages

    response = llm.invoke(messages)

    return {
        "messages": [response]
    }


# ==========================================
# STEP 10: BUILD LANGGRAPH WORKFLOW
# ==========================================

graph_builder = StateGraph(ChatState)

graph_builder.add_node(
    "chatbot",
    chatbot_node
)

graph_builder.add_edge(
    START,
    "chatbot"
)

graph_builder.add_edge(
    "chatbot",
    END
)


# ==========================================
# STEP 11: ADD CONVERSATION MEMORY
# ==========================================

memory = InMemorySaver()

chatbot_graph = graph_builder.compile(
    checkpointer=memory
)


# ==========================================
# STEP 12: CHATBOT RESPONSE FUNCTION
# ==========================================

def get_ai_response(user_message, session_id):

    config = {
        "configurable": {
            "thread_id": session_id
        }
    }

    result = chatbot_graph.invoke(
        {
            "messages": [
                HumanMessage(content=user_message)
            ]
        },
        config=config
    )

    return result["messages"][-1].content


# ==========================================
# STEP 13: RUN CHATBOT
# ==========================================

if __name__ == "__main__":

    session_number = 1
    session_id = f"yash_langgraph_{session_number}"

    print("\n========================================")
    print("             ROLE MIND AI")
    print("========================================")
    print("LangGraph Chatbot with Memory is ready!")
    print("----------------------------------------")
    print("Framework: LangGraph")
    print("Model: Groq GPT-OSS-120B")
    print("Memory: InMemorySaver")
    print("Context: Latest 8 messages")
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
                session_id = f"yash_langgraph_{session_number}"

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
