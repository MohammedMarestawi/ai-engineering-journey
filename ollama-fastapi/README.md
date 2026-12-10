# Leo – Local Python Teacher API

A REST API built with **FastAPI** that answers beginner Python questions using a local AI model (**Ollama** + **llama3.2:1b**).
Runs fully on my own computer: no internet, no API key.

## How it works

1. **Guard:** the model answers only `YES` or `NO`: is the question about Python?
2. If `NO`, the code returns: *"Sorry, I only help with Python."*
3. If `YES`, **Leo** (a friendly teacher persona) answers in simple words.

## Tech stack

Python · FastAPI · Ollama · Docker · llama3.2:1b

## Run

```bash
docker start ollama
source .venv/bin/activate
python -m fastapi dev server.py
```

Open: http://127.0.0.1:8000/docs

## What I learned

- Running a local LLM with Ollama in Docker
- Building a REST API with FastAPI (GET, POST, `/docs`)
- Using a system prompt to give the model a persona
- Small models don't always follow rules, so the final decision is made in code