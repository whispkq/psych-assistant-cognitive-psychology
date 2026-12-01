import json
import os

# Пути считаем относительно расположения этого файла tools.py,
# чтобы код работал, откуда бы ты его ни запускал.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GLOSSARY_PATH = os.path.join(BASE_DIR, "data", "glossary.json")
NOTES_DIR = os.path.join(BASE_DIR, "data", "notes")


def lookup_glossary(term: str) -> str:
    """Ищет термин в глоссарии. Возвращает определение или сообщение, что термин не найден."""
    with open(GLOSSARY_PATH, "r", encoding="utf-8") as f:
        glossary = json.load(f)

    term_lower = term.strip().lower()
    for key, value in glossary.items():
        if key.lower() == term_lower or term_lower in key.lower():
            return f"{key}: {value}"
    return f"Термин '{term}' не найден в глоссарии."


def read_notes(topic: str) -> str:
    """Читает заметки по теме. Возвращает текст или сообщение, что тема не найдена."""
    filename = os.path.join(NOTES_DIR, f"{topic}.txt")
    if not os.path.exists(filename):
        return f"Заметки по теме '{topic}' не найдены."
    with open(filename, "r", encoding="utf-8") as f:
        return f.read()


# Описание инструментов для модели (tool calling)
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_glossary",
            "description": "Ищет определение термина в глоссарии по когнитивной психологии и ПРЛ.",
            "parameters": {
                "type": "object",
                "properties": {
                    "term": {"type": "string", "description": "Термин для поиска"}
                },
                "required": ["term"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_notes",
            "description": "Читает заметки по теме. Доступные темы: definition, bpd_connection, examples.",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string", "description": "Название файла заметок без .txt"}
                },
                "required": ["topic"],
            },
        },
    },
]