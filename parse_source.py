"""
Извлекает текст из data/source.pdf и сохраняет в data/source.txt.

Опциональный скрипт из чек-листа. Проверяет, что извлечено достаточно текста
(не менее 5000 символов), и предупреждает о кракозябрах (проблема кодировки PDF).

Использование:
    python3 parse_source.py
"""

import os
import re
import sys

try:
    from pypdf import PdfRead
except ImportError:
    print("❌ Не установлен pypdf. Установи: python3 -m pip install pypdf")
    sys.exit(1)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_PATH = os.path.join(BASE_DIR, "data", "source.pdf")
TXT_PATH = os.path.join(BASE_DIR, "data", "source.txt")

MIN_CHARS = 5000
MIN_CYRILLIC_RATIO = 0.3  # минимум 30% кириллических букв от всех букв


def extract_text_from_pdf(pdf_path: str) -> str:
    """Извлекает текст со всех страниц PDF и склеивает."""
    reader = PdfReader(pdf_path)
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        pages.append(text)
        print(f"  Страница {i}/{len(reader.pages)}: {len(text)} символов")
    return "\n\n".join(pages)


def clean_text(text: str) -> str:
    """Убирает лишние пробелы, повторяющиеся переводы строк, мусорные символы."""
    # Заменяем неразрывные пробелы и табы на обычные
    text = text.replace("\xa0", " ").replace("\t", " ")
    # Схлопываем 3+ переносов строк в 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Убираем пробелы в начале/конце строк
    text = "\n".join(line.strip() for line in text.splitlines())
    # Схлопываем 2+ пробелов в 1 (но не трогаем переносы)
    text = re.sub(r"[ ]{2,}", " ", text)
    return text.strip()


def cyrillic_ratio(text: str) -> float:
    """Считает долю кириллических букв от всех букв в тексте."""
    cyr = len(re.findall(r"[а-яА-ЯёЁ]", text))
    lat = len(re.findall(r"[a-zA-Z]", text))
    total = cyr + lat
    if total == 0:
        return 0.0
    return cyr / total


def main():
    if not os.path.exists(PDF_PATH):
        print(f"❌ Файл не найден: {PDF_PATH}")
        print("   Положи PDF в data/ и переименуй в source.pdf")
        sys.exit(1)

    print(f"📄 Читаю: {PDF_PATH}")
    raw = extract_text_from_pdf(PDF_PATH)
    print(f"\n📊 Всего извлечено: {len(raw)} символов (до очистки)")

    if len(raw) < MIN_CHARS:
        print(f"\n❌ Извлечено меньше {MIN_CHARS} символов. Файл НЕ сохранён.")
        print("   Возможные причины: PDF — сканы (нужен OCR), защищён паролем, "
              "или текст действительно короткий.")
        sys.exit(2)

    cleaned = clean_text(raw)
    print(f"📊 После очистки: {len(cleaned)} символов")

    # Проверка на кракозябры
    ratio = cyrillic_ratio(cleaned)
    print(f"🔤 Доля кириллицы: {ratio:.0%}")

    if ratio < MIN_CYRILLIC_RATIO:
        print(
            f"\n⚠️  ВНИМАНИЕ: кириллицы меньше {MIN_CYRILLIC_RATIO:.0%}. "
            "Похоже, в PDF проблемы с кодировкой шрифта — часть текста "
            "выглядит как 'Ââå äå íèå'. Текст сохранён, но проверь его глазами."
        )

    with open(TXT_PATH, "w", encoding="utf-8") as f:
        f.write(cleaned)

    print(f"\n✅ Сохранено: {TXT_PATH}")
    print(f"   Размер: {len(cleaned)} символов")

    # Быстрый preview — первые 500 символов
    print("\n--- ПЕРВЫЕ 500 СИМВОЛОВ ---")
    print(cleaned[:500])
    print("...")


if __name__ == "__main__":
    main()