import os
import random

DATA_FOLDER = "data"

CHAPTER_FILES = {
    "All chapters": None,
    **{f"Chapter {i}": f"chapter{i:02}.txt" for i in range(1, 14)},
}


def load_qa_from_files(folder, filenames):
    items = []

    for fname in filenames:
        path = os.path.join(folder, fname)
        if not os.path.isfile(path):
            continue

        with open(path, "r", encoding="utf-8") as f:
            raw = f.read().strip()

        blocks = [b.strip() for b in raw.split("\n\n") if b.strip()]

        for block in blocks:
            lines = [l.strip() for l in block.splitlines() if l.strip()]

            q = next((l[2:].strip() for l in lines if l.lower().startswith("q:")), None)
            a = next((l[2:].strip() for l in lines if l.lower().startswith("a:")), None)

            choices = [
                l.split(":", 1)[1].strip()
                for l in lines
                if l.lower().startswith(("c1:", "c2:", "c3:", "c4:"))
            ]

            if q and a:
                items.append({
                    "question": q,
                    "answer": a,
                    "choices": choices if choices else []
                })

    return items


def clean_answer(answer, choices):
    a = answer.lower()

    if "all of the above" in a:
        return ", ".join([c for c in choices if "all of the above" not in c.lower()])

    if "none of the above" in a:
        return "None of the listed options are correct."

    return answer


def build_mc_options(items, index, num_options=4):
    item = items[index]
    answer = item["answer"]

    if item["choices"]:
        options = item["choices"][:]
    else:
        others = [x["answer"] for i, x in enumerate(items) if i != index]
        random.shuffle(others)
        options = [answer] + others[:num_options - 1]

    options = list(dict.fromkeys(options))

    if answer not in options:
        options[0] = answer

    random.shuffle(options)

    return options, answer


def load_questions_for_chapter(chapter_label):
    if chapter_label == "All chapters":
        files = [f for f in CHAPTER_FILES.values() if f]
    else:
        files = [CHAPTER_FILES.get(chapter_label)]

    return load_qa_from_files(DATA_FOLDER, files)