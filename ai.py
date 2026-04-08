import os
import requests
import json

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3:8b-instruct-q4_K_M"

BOOKS_MAIN = "books/main"
BOOKS_BACKUP = "books/backup"


def load_books():
    texts = []
    for folder in [BOOKS_MAIN, BOOKS_BACKUP]:
        if not os.path.exists(folder):
            continue

        for file in os.listdir(folder):
            if file.endswith(".txt"):
                with open(os.path.join(folder, file), "r", encoding="utf-8") as f:
                    texts.append(f.read())

    return "\n".join(texts)


BOOK_CONTENT = load_books()


def search_books(question):
    q_words = question.lower().split()
    results = []

    for line in BOOK_CONTENT.split("\n"):
        if any(word in line.lower() for word in q_words):
            results.append(line)

    return "\n".join(results[:10])


def ask_ai_stream(question):
    if not question.strip():
        yield "Please ask a question."
        return

    try:
        context = search_books(question)

        prompt = f"""
You are Raphael, a warm and thoughtful massage therapy study assistant.

Use textbook knowledge FIRST when possible.

TEXTBOOK:
{context}

QUESTION:
{question}
"""

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": True
            },
            stream=True,
            timeout=60
        )

        for line in response.iter_lines():
            if line:
                try:
                    data = json.loads(line.decode("utf-8"))
                    if "response" in data:
                        yield data["response"]
                except:
                    continue

    except Exception as e:
        yield f"Error: {e}"