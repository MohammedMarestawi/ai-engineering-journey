# Leo – Python Teacher Model for Open WebUI

**Leo** is a custom AI model that only answers beginner Python questions.
I built it with **FastAPI** as an **OpenAI-compatible API**, so it can be used in any chat interface, for example **Open WebUI**.
It runs fully on my own computer with **Ollama** and **llama3.2:1b**: no internet, no API key.

## How it works

```
Open WebUI  →  FastAPI (Leo)  →  Ollama (llama3.2:1b)
```

1. **Guard:** the model only decides `YES` or `NO`: is the question about Python?
2. **Code decides:** if `NO`, the API returns *"Sorry, I only help with Python."*
3. **Leo answers:** if `YES`, Leo explains in simple words with a small code example.

Why a guard? A small 1B model ignored the "refuse" rule in the system prompt
(it still answered "Madrid"). Moving the decision into code made it reliable.

## Features

- OpenAI-compatible endpoints: `GET /v1/models` and `POST /v1/chat/completions`
- Streaming answers (text appears word by word)
- Conversation history is sent to the model
- Custom persona with a system prompt

## Tech stack

Python · FastAPI · Pydantic · Ollama · Docker · Open WebUI

## Run

```bash
docker start ollama
source ../.venv/bin/activate
python -m fastapi dev server.py --host 0.0.0.0
```

`--host 0.0.0.0` lets Open WebUI (running in Docker) reach the server.

## Connect to Open WebUI

Admin Panel → Settings → Connections → **+** → OpenAI-Compatible (Chat Completions)

| Field | Value |
| --- | --- |
| URL | `http://host.docker.internal:8000/v1` |
| Key | any text, e.g. `leo` |

Then choose **leo** in the model list.

## Example

| Question | Leo's answer |
| --- | --- |
| What is a list in Python? | Explains lists with a short example |
| What is the capital of Spain? | Sorry, I only help with Python. |

## What I learned

- How the OpenAI API format works, and how to build my own compatible server
- Server-Sent Events (streaming) with FastAPI `StreamingResponse`
- Small models are not reliable at following rules, so important decisions belong in code
- Docker networking: `host.docker.internal` and `--host 0.0.0.0`