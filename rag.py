import os
import chromadb
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.Client()

main_collection = client.get_or_create_collection("main_books")
backup_collection = client.get_or_create_collection("backup_books")

MAIN_FOLDER = "books/main"
BACKUP_FOLDER = "books/backup"

def load_books():

    def process(folder, collection, prefix):
        if not os.path.exists(folder):
            return

        for file in os.listdir(folder):
            if not file.endswith(".txt"):
                continue

            path = os.path.join(folder, file)

            with open(path, encoding="utf-8") as f:
                text = f.read()

            # chunk text
            size = 500
            chunks = [text[i:i+size] for i in range(0, len(text), size)]

            for i, chunk in enumerate(chunks):
                if chunk.strip():
                    emb = model.encode(chunk).tolist()
                    collection.add(
                        documents=[chunk],
                        embeddings=[emb],
                        ids=[f"{prefix}_{file}_{i}"]
                    )

    process(MAIN_FOLDER, main_collection, "main")
    process(BACKUP_FOLDER, backup_collection, "backup")


def search_books(query):
    emb = model.encode(query).tolist()

    main = main_collection.query(
        query_embeddings=[emb],
        n_results=4
    )["documents"][0]

    if main:
        return main, "main"

    backup = backup_collection.query(
        query_embeddings=[emb],
        n_results=4
    )["documents"][0]

    return backup, "backup"