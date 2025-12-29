import json
from pathlib import Path
from difflib import SequenceMatcher

BASE_DIR = Path(__file__).resolve().parent.parent.parent
QA_PATH = BASE_DIR / "knowledge" / "qa.json"

def load_data():
    if not QA_PATH.exists():
        return []
    with open(QA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_new_qa(question, answer):
    data = load_data()

    for item in data:
        if item["q"].lower() == question.lower():
            return

    data.append({"q": question, "a": answer})

    with open(QA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def similarity(a, b):
    return SequenceMatcher(None, a, b).ratio()

def find_best_answer(user_input, threshold=0.85):
    data = load_data()

    best_score = 0
    best_answer = None

    for item in data:
        score = similarity(user_input, item["q"].lower())
        if score > best_score:
            best_score = score
            best_answer = item["a"]

    if best_score >= threshold:
        return best_answer, best_score

    return None, 0
