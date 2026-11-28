
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("Groq API key not found. Check your .env file.")

client = Groq(api_key=api_key)

SYSTEM_PROMPT = """
You are RoleMind AI, an intelligent AI assistant.
You help users with programming, technology,
learning and problem-solving.

Always provide helpful and clear answers.
"""

def get_ai_response(user_message):

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message}
        ],
        temperature=0.7,
        max_completion_tokens=1024
    )

    return response.choices[0].message.content


if __name__ == "__main__":

    print("\n==============================")
    print("       ROLE MIND AI")
    print("==============================")
    print("AI Assistant is ready!")
    print("Type 'exit' to stop.\n")

    while True:

        user_input = input("You: ")

        if user_input.lower() == "exit":
            print("RoleMind AI: Goodbye!")
            break

        if not user_input.strip():
            continue

        try:
            answer = get_ai_response(user_input)
            print("\nRoleMind AI:", answer, "\n")

        except Exception as error:
            print("\nError:", error, "\n")
