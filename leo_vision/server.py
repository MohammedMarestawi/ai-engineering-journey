import json
import time
import uuid

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from ollama import Client
from transformers import pipeline

app = FastAPI()
client = Client(host="http://localhost:11434")

TEXT_MODEL = "llama3.2:1b"                           
VISION_MODEL = "HuggingFaceTB/SmolVLM-256M-Instruct"  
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

vision_pipe = None  



def get_text(content) -> str:
    """Return only the text from a message (string or list of parts)."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for p in content:
            text = p.get("text", "")
            if p.get("type") == "text" and not text.startswith("<attached_files>"):
                parts.append(text)
        return " ".join(parts).strip()
    return ""


def get_image(content) -> str | None:
    """Return the first picture in a message, or None."""
    if isinstance(content, list):
        for p in content:
            if p.get("type") == "image_url":
                return p["image_url"]["url"]   
    return None


def is_python_question(message: str) -> bool:
    response = client.chat(
        model=TEXT_MODEL,
        messages=[
            {"role": "system", "content": GUARD_PROMPT},
            {"role": "user", "content": f"Question: {message}"},
        ],
    )
    answer = response.message.content.strip().upper()
    return answer.startswith("YES")


def look_at_image(image: str, question: str) -> str:
    global vision_pipe
    if vision_pipe is None:
        vision_pipe = pipeline("image-text-to-text", model=VISION_MODEL)

    messages = [
        {
            "role": "user",
            "content": [
                {"type": "image", "url": image},
                {"type": "text", "text": question or "Describe this picture."},
            ],
        }
    ]
    result = vision_pipe(text=messages, max_new_tokens=100, return_full_text=False)
    return result[0]["generated_text"].strip()



@app.get("/")
def read_root():
    return {"Hello": "World"}



class Message(BaseModel):
    role: str
    content: str | list[dict] | None = ""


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
    last = request.messages[-1]
    question = get_text(last.content)
    image = get_image(last.content)

  
    if image:
        mode = "vision"                      
    elif is_python_question(question):
        mode = "leo"                         
    else:
        mode = "refuse"                     

    history = [
        {"role": m.role, "content": get_text(m.content)}
        for m in request.messages
        if m.role != "system"
    ]
    leo_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

    if request.stream:
        def generate():
            if mode == "vision":
                yield make_chunk(chat_id, look_at_image(image, question))
            elif mode == "leo":
                for part in client.chat(model=TEXT_MODEL, messages=leo_messages, stream=True):
                    yield make_chunk(chat_id, part.message.content)
            else:
                yield make_chunk(chat_id, REFUSAL)
            yield make_chunk(chat_id, finish="stop")
            yield "data: [DONE]\n\n"

        return StreamingResponse(generate(), media_type="text/event-stream")

    if mode == "vision":
        answer = look_at_image(image, question)
    elif mode == "leo":
        answer = client.chat(model=TEXT_MODEL, messages=leo_messages).message.content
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