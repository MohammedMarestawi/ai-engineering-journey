# Image Q&A with Hugging Face

A small Python script that gives an AI model a **picture and a question**, and gets a text answer.
It runs locally with **Hugging Face Transformers** and the small vision model **SmolVLM-256M-Instruct** (about 0.5 GB).

## How it works

```
Picture → Pillow + torchvision → SmolVLM (PyTorch) → Answer
```

Example: a picture of candy + *"What animal is on the candy?"* → **"The candy has a turtle animal."**

## Tech stack

Python · Hugging Face Transformers · PyTorch · Pillow · torchvision

## Setup

```bash
brew install hf
hf auth login
python -m pip install transformers torch pillow torchvision
```

## Run

```bash
python hf_basic/main.py
```

To use your own picture, change the image line to:

```python
{"type": "image", "path": "hf_basic/test.jpg"},
```

## What I learned

- Hugging Face is a library of AI models; `transformers` runs them and `torch` does the math
- `pipeline` loads and runs a model in one line
- Vision models need extra tools to read pictures (Pillow, torchvision)
- Always check the model size first: Gemma 3 4B (8.6 GB) was too big for my 8 GB Mac, so I switched to SmolVLM (0.5 GB)
- `-pt` models are raw; `-it` / `-Instruct` models are trained to answer questions