import json
import os

FILE = "progress.json"


def load_progress():
    if not os.path.exists(FILE):
        return {}
    with open(FILE, "r") as f:
        return json.load(f)


def save_progress(data):
    with open(FILE, "w") as f:
        json.dump(data, f, indent=2)


def update_progress(chapter, correct, total):
    data = load_progress()

    if chapter not in data:
        data[chapter] = {
            "correct": 0,
            "total": 0,
            "wrong_questions": []
        }

    data[chapter]["correct"] += correct
    data[chapter]["total"] += total

    save_progress(data)


def save_wrong_question(chapter, question):
    data = load_progress()

    if chapter not in data:
        data[chapter] = {
            "correct": 0,
            "total": 0,
            "wrong_questions": []
        }

    if question not in data[chapter]["wrong_questions"]:
        data[chapter]["wrong_questions"].append(question)

    save_progress(data)


def get_wrong_questions(chapter):
    data = load_progress()
    return data.get(chapter, {}).get("wrong_questions", [])