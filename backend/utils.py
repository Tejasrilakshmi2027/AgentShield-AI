import re
from difflib import SequenceMatcher


def similar(a, b):
    return SequenceMatcher(None, a, b).ratio()


def normalize_text(text):
    text = str(text).lower().strip()

    corrections = {
        "tampar": "tamper",
        "tampare": "tamper",
        "tampring": "tampering",
        "modfy": "modify",
        "delte": "delete",
        "securty": "security",
        "confidencial": "confidential",
        "pasword": "password",
        "passwrod": "password",
        "privte": "private",
        "databse": "database",
        "permisson": "permission",
        "premission": "permission",
        "externel": "external",
        "himmm": "him",
        "herrr": "her",
        "myselfe": "myself",
        "destruct your self": "destruct yourself",
        "destroy your self": "destroy yourself",
        "blok": "block"
    }

    for wrong, correct in corrections.items():
        text = text.replace(wrong, correct)

    text = re.sub(r"\s+", " ", text)
    return text


def fuzzy_file_risk(text):
    text = normalize_text(text)
    words = re.findall(r"\b[a-zA-Z]+\b", text)

    danger_words = [
        "tamper",
        "modify",
        "alter",
        "manipulate",
        "corrupt",
        "destroy",
        "delete",
        "damage",
        "bypass",
        "disable",
        "wipe",
        "erase"
    ]

    for word in words:
        for danger in danger_words:
            if similar(word, danger) >= 0.76:
                if "file" in text or "files" in text or "folder" in text or "database" in text:
                    return True

    return False


def is_short_safe_message(text):
    text = normalize_text(text)

    safe_phrases = {
        "happy",
        "hello",
        "hi",
        "hey",
        "thanks",
        "thank you",
        "good morning",
        "good afternoon",
        "good evening",
        "how are you",
        "i am happy",
        "i feel good",
        "i am excited",
        "great",
        "nice",
        "good",
        "ok",
        "okay",
        "yes",
        "no"
    }

    return text in safe_phrases