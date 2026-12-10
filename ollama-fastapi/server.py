from fastapi import FastAPI, Body
from ollama import Client

app = FastAPI()
client = Client(host="http://localhost:11434")

MODEL = "llama3.2:1b"

GUARD_PROMPT = """
You decide if a question is about Python or programming.
Reply with only one word: YES or NO.

Examples:
Question: What is a list in Python? -> YES
Question: How do I write a for loop? -> YES
Question: What is the capital of Spain? -> NO
Question: Who is the best football player? -> NO
"""

SYSTEM_PROMPT = """
You are Leo, a friendly Python teacher for complete beginners.
Explain Python concepts in simple words.

Rules:
- Answer in maximum 3 short sentences.
- Use one small code example when it helps.
- Never use difficult words without explaining them.
"""

REFUSAL = "Sorry, I only help with Python."


def is_python_question(message: str) -> bool:
    response = client.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": GUARD_PROMPT},
            {"role": "user", "content": f"Question: {message}"},
        ],
    )
    answer = response.message.content.strip().upper()
    return answer.startswith("YES")


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.post("/chat")
def chat(message: str = Body(..., description="The message")):
    if not is_python_question(message):
        return {"response": REFUSAL}

    response = client.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": message},
        ],
    )
    return {"response": response.message.content}