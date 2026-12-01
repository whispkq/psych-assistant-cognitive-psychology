import json
from agents import answer_agent, critic_agent, corrector_agent, judge_agent


def run_pipeline(question: str, verbose: bool = True) -> dict:
    """Прогоняет вопрос через всех четырёх агентов.
    Возвращает словарь с результатами каждого шага.
    """
    if verbose:
        print(f"\n>>> Вопрос: {question}\n")

    if verbose:
        print(">>> [1/4] Ответчик думает...")
    answer = answer_agent(question)

    if verbose:
        print(">>> [2/4] Критик проверяет...")
    critique = critic_agent(question, answer)

    if verbose:
        print(">>> [3/4] Корректор переписывает...")
    improved = corrector_agent(question, answer, critique)

    if verbose:
        print(">>> [4/4] Судья оценивает...")
    verdict = judge_agent(question, answer, improved, critique)

    return {
        "question": question,
        "answer": answer,
        "critique": critique,
        "improved": improved,
        "score": verdict["score"],
        "reason": verdict["reason"],
    }


def evaluate_questions(path: str = "test_questions.json") -> list:
    """Прогоняет все тестовые вопросы и возвращает список результатов.
    Для каждого вопроса проверяет, есть ли ключевые слова в финальном ответе.
    """
    with open(path, "r", encoding="utf-8") as f:
        questions = json.load(f)

    results = []
    for item in questions:
        q = item["question"]
        kws = [k.lower() for k in item["keywords"]]
        print(f"\n===== Вопрос {item['id']}/{len(questions)} =====")
        print(q)

        r = run_pipeline(q, verbose=False)

        answer_lower = r["improved"].lower()
        found = [kw for kw in kws if kw in answer_lower]

        results.append({
            "id": item["id"],
            "question": q,
            "score": r["score"],
            "keywords_found": found,
            "keywords_total": len(kws),
            "keywords_ok": len(found) == len(kws),
            "improved": r["improved"],
            "reason": r["reason"],
        })

        print(f"  Оценка: {r['score']}/10")
        print(f"  Ключевых слов найдено: {len(found)}/{len(kws)} "
              f"({', '.join(found) if found else '—'})")

    return results


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "eval":
        # Запуск: python3 multi_agent_core.py eval
        results = evaluate_questions()

        scores = [r["score"] for r in results if r["score"] > 0]
        avg = sum(scores) / len(scores) if scores else 0
        kw_ok = sum(1 for r in results if r["keywords_ok"])

        print("\n" + "=" * 60)
        print("ИТОГИ ОЦЕНКИ")
        print("=" * 60)
        print(f"Вопросов: {len(results)}")
        print(f"Средняя оценка судьи: {avg:.1f}/10")
        print(f"Ключевые слова найдены полностью: {kw_ok}/{len(results)}")
    else:
        # Обычный ручной тест одного вопроса
        q = "Что такое катастрофизация и как она проявляется при ПРЛ?"
        result = run_pipeline(q)

        print("\n" + "=" * 60)
        print("ИТОГОВЫЙ РЕЗУЛЬТАТ")
        print("=" * 60)
        print("\n--- ИСХОДНЫЙ ОТВЕТ ---")
        print(result["answer"])
        print("\n--- ЗАМЕЧАНИЯ КРИТИКА ---")
        print(result["critique"])
        print("\n--- ИСПРАВЛЕННЫЙ ОТВЕТ ---")
        print(result["improved"])
        print("\n--- ОЦЕНКА СУДЬИ ---")
        print(f"Балл: {result['score']}/10")
        print(f"Причина: {result['reason']}")