import json
import time
import uuid

from fastapi import FastAPI, Body
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from ollama import Client

app = FastAPI()
client = Client(host="http://localhost:11434")

MODEL = "llama3.2:1b"
REFUSAL = "Sorry, I only help with Python."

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



class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    model: str
    messages: list[Message]
    stream: bool = False


def make_chunk(chat_id: str, text: str | None = None, finish: str | None = None) -> str:
    delta = {"content": text} if text is not None else {}
    data = {
        "id": chat_id,
        "object": "chat.completion.chunk",
        "created": int(time.time()),
        "model": "leo",
        "choices": [{"index": 0, "delta": delta, "finish_reason": finish}],
    }
    return f"data: {json.dumps(data)}\n\n"


@app.get("/v1/models")
def list_models():
    return {
        "object": "list",
        "data": [
            {"id": "leo", "object": "model", "created": int(time.time()), "owned_by": "mohammed"}
        ],
    }


@app.post("/v1/chat/completions")
def chat_completions(request: ChatRequest):
    chat_id = f"chatcmpl-{uuid.uuid4().hex}"
    last_question = request.messages[-1].content

    history = [m.model_dump() for m in request.messages if m.role != "system"]
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

    allowed = is_python_question(last_question)

    if request.stream:
        def generate():
            if not allowed:
                yield make_chunk(chat_id, REFUSAL)
            else:
                for part in client.chat(model=MODEL, messages=messages, stream=True):
                    yield make_chunk(chat_id, part.message.content)
            yield make_chunk(chat_id, finish="stop")
            yield "data: [DONE]\n\n"

        return StreamingResponse(generate(), media_type="text/event-stream")

    if allowed:
        response = client.chat(model=MODEL, messages=messages)
        answer = response.message.content
    else:
        answer = REFUSAL

    return {
        "id": chat_id,
        "object": "chat.completion",
        "created": int(time.time()),
        "model": "leo",
        "choices": [
            {"index": 0, "message": {"role": "assistant", "content": answer}, "finish_reason": "stop"}
        ],
    }