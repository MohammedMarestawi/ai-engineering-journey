# Leo Vision

A custom AI model for **Open WebUI** that answers Python questions **and** describes pictures.
Runs fully on my Mac with **Ollama** and **Hugging Face**: no API key.

## How it works

- **Picture** → SmolVLM (Hugging Face) describes it
- **Python question** → Leo (Ollama, llama3.2:1b) explains it
- **Anything else** → *"Sorry, I only help with Python."*

The code decides the route (router + guard), not the model.

## Tech stack

Python · FastAPI · Ollama · Docker · Hugging Face Transformers · PyTorch · Open WebUI

## Run

```bash
docker start ollama
python -m fastapi dev server.py --host 0.0.0.0
```

In Open WebUI, add the connection `http://host.docker.internal:8000/v1` and choose **leo**.

## What I learned

- Open WebUI sends pictures as base64 inside the message
- `content: str | list[dict]` fixed a 422 error
- One API can combine models from different tools