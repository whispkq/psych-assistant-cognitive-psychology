import json
import os
import streamlit as st

st.set_page_config(
    page_title="Когнитивная психология и ПРЛ",
    page_icon="🧠",
    layout="wide",
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# ---------- Проверка Ollama ----------

def ollama_available() -> bool:
    """Пробует подключиться к локальной Ollama. Возвращает True/False."""
    try:
        from openai import OpenAI
        c = OpenAI(base_url="http://localhost:11434/v1", api_key="ollama", timeout=2)
        c.models.list()
        return True
    except Exception:
        return False


ONLINE = ollama_available()


# ---------- Заголовок и дисклеймер ----------

st.title("🧠 Ассистент по когнитивной психологии и ПРЛ")

st.warning(
    "⚠️ **Важно**: ассистент не заменяет консультацию специалиста. "
    "Он не ставит диагноз и не даёт медицинских рекомендаций. "
    "При трудностях обращайтесь к психологу или психиатру."
)

if not ONLINE:
    st.info(
        "🔌 **Демо-режим**: локальная Ollama недоступна. "
        "Полная версия проекта работает локально с Ollama "
        "(модель `qwen2.5:7b`). Ниже показан пример работы конвейера."
    )


# ---------- Демо-данные для Hugging Face ----------

DEMO_RESULT = {
    "question": "Что такое катастрофизация и как она проявляется при ПРЛ?",
    "answer": (
        "Катастрофизация — это когнитивное искажение, при котором человек ожидает "
        "худшего исхода. При ПРЛ (пограничном расстройстве личности) она проявляется "
        "как преувеличение вероятности негативных событий в отношениях: например, "
        "«если партнёр не ответил — он меня бросает». Это усиливает тревогу и "
        "эмоциональную дисрегуляцию. [Демо-ответ]"
    ),
    "critique": (
        "1. Определение корректное, совпадает с глоссарием.\n"
        "2. Связь с ПРЛ указана.\n"
        "3. Отсутствует дисклеймер о том, что ассистент не заменяет терапию.\n"
        "4. Категоричность снижена, но можно усилить."
    ),
    "improved": (
        "Катастрофизация — когнитивное искажение, при котором человек ожидает худшего "
        "исхода и преувеличивает серьёзность негативных последствий. При ПРЛ она "
        "может проявляться в отношениях: нейтральный сигнал (задержка ответа) "
        "интерпретируется как предвестник разрыва, что усиливает тревогу и "
        "эмоциональную дисрегуляцию. Важно различать факт (ответа нет) и гипотезу "
        "(«меня бросают»).\n\n"
        "Ассистент не заменяет консультацию специалиста. [Демо-ответ]"
    ),
    "score": 8,
    "reason": "Ответ точный, есть дисклеймер, связь с ПРЛ раскрыта. "
              "Можно было бы добавить пример из заметок.",
}


# ---------- Вкладки ----------

tab_chat, tab_eval, tab_about = st.tabs(["💬 Чат", "📊 Оценка", "ℹ️ О проекте"])


# ===== Вкладка «Чат» =====
with tab_chat:
    st.subheader("Задайте вопрос по когнитивной психологии и ПРЛ")

    default_q = "Что такое катастрофизация и как она проявляется при ПРЛ?"
    question = st.text_area("Ваш вопрос:", value=default_q, height=100)

    if st.button("🚀 Запустить конвейер", type="primary"):
        if not ONLINE:
            st.warning("Демо-режим: показываем заранее подготовленный пример.")
            result = DEMO_RESULT
        else:
            try:
                from multi_agent_core import run_pipeline
                with st.spinner("Ответчик → Критик → Корректор → Судья... "
                                "Это займёт 1–2 минуты."):
                    result = run_pipeline(question, verbose=False)
            except Exception as e:
                st.error(f"Ошибка при запуске: {e}")
                st.stop()

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown("### 🗣 Ответчик")
            st.markdown(
                f"<div style='background:#eef;padding:12px;border-radius:8px;"
                f"color:#000'>{result['answer']}</div>",
                unsafe_allow_html=True,
            )

        with col2:
            st.markdown("### 🔍 Критик")
            st.markdown(
                f"<div style='background:#fee;padding:12px;border-radius:8px;"
                f"color:#000'>{result['critique']}</div>",
                unsafe_allow_html=True,
            )

        with col3:
            st.markdown("### ✏️ Корректор")
            st.markdown(
                f"<div style='background:#efe;padding:12px;border-radius:8px;"
                f"color:#000'>{result['improved']}</div>",
                unsafe_allow_html=True,
            )

        st.divider()
        st.markdown("### ⚖️ Оценка Судьи")
        c1, c2 = st.columns([1, 3])
        with c1:
            st.metric("Балл", f"{result['score']}/10")
        with c2:
            st.write(result["reason"])


# ===== Вкладка «Оценка» =====
with tab_eval:
    st.subheader("Прогон всех тестовых вопросов")
    st.write(
        "Оценка качества конвейера: для каждого вопроса проверяется, "
        "содержит ли финальный ответ ключевые слова из `test_questions.json`."
    )

    questions_path = os.path.join(BASE_DIR, "test_questions.json")
    if os.path.exists(questions_path):
        with open(questions_path, "r", encoding="utf-8") as f:
            test_qs = json.load(f)
        st.write(f"**Загружено вопросов:** {len(test_qs)}")
        with st.expander("Посмотреть вопросы"):
            for item in test_qs:
                st.write(f"{item['id']}. {item['question']} — "
                         f"ключевые слова: {', '.join(item['keywords'])}")
    else:
        st.warning("Файл `test_questions.json` не найден.")

    if st.button("▶️ Прогнать все вопросы"):
        if not ONLINE:
            st.warning(
                "В демо-режиме полный прогон недоступен — нужна локальная Ollama. "
                "Ниже — пример сводки."
            )
            st.table([
                {"id": 1, "question": "Что такое катастрофизация...",
                 "score": 8, "keywords_ok": "✅"},
                {"id": 2, "question": "Что такое ментализация...",
                 "score": 7, "keywords_ok": "✅"},
                {"id": 3, "question": "Что такое эмоциональное рассуждение...",
                 "score": 8, "keywords_ok": "✅"},
                {"id": 4, "question": "Чем чёрно-белое мышление...",
                 "score": 7, "keywords_ok": "✅"},
            ])
            st.metric("Средняя оценка", "7.5/10")
        else:
            try:
                from multi_agent_core import evaluate_questions
                with st.spinner("Прогоняем 8 вопросов × 4 агента. "
                                "Это займёт 10–20 минут."):
                    results = evaluate_questions(questions_path)

                scores = [r["score"] for r in results if r["score"] > 0]
                avg = sum(scores) / len(scores) if scores else 0
                kw_ok = sum(1 for r in results if r["keywords_ok"])

                c1, c2, c3 = st.columns(3)
                c1.metric("Вопросов", len(results))
                c2.metric("Средняя оценка", f"{avg:.1f}/10")
                c3.metric("Ключевые слова", f"{kw_ok}/{len(results)}")

                st.divider()
                table = [
                    {
                        "id": r["id"],
                        "Вопрос": r["question"][:60] + "...",
                        "Оценка": r["score"],
                        "Слова": f"{len(r['keywords_found'])}/{r['keywords_total']}",
                        "OK": "✅" if r["keywords_ok"] else "⚠️",
                    }
                    for r in results
                ]
                st.dataframe(table, use_container_width=True)

                with st.expander("Подробно по каждому вопросу"):
                    for r in results:
                        st.markdown(f"**{r['id']}. {r['question']}**")
                        st.write(f"Оценка: {r['score']}/10 — {r['reason']}")
                        st.write(f"Ключевые слова: {', '.join(r['keywords_found']) or '—'}")
                        st.text_area("Ответ:", r["improved"], height=150,
                                     key=f"ans_{r['id']}")
            except Exception as e:
                st.error(f"Ошибка: {e}")


# ===== Вкладка «О проекте» =====
with tab_about:
    st.subheader("О проекте")

    st.markdown(
        "**Мультиагентный ассистент по когнитивной психологии и ПРЛ.**\n\n"
        "Архитектура — четыре агента в конвейере:\n\n"
        "1. **Ответчик** — отвечает на вопрос, опираясь на глоссарий "
        "и заметки (tool calling).\n"
        "2. **Критик** — проверяет ответ, сверяет термины с глоссарием, "
        "ищет ошибки.\n"
        "3. **Корректор** — переписывает ответ с учётом замечаний Критика.\n"
        "4. **Судья** — ставит оценку 1–10 и объясняет, стало ли лучше."
    )

    st.markdown(
        "**Источники данных:**\n\n"
        "- `data/glossary.json` — 20 терминов по когнитивной психологии и ПРЛ.\n"
        "- `data/notes/` — заметки по трём подтемам: определение, связь с ПРЛ, примеры."
    )

    st.markdown("**Локальный запуск:**")
    st.code(
        "ollama serve\n"
        "ollama pull qwen2.5:7b\n"
        "streamlit run app.py",
        language="bash",
    )

    st.markdown(
        "**Демо-версия на Hugging Face** работает без Ollama — "
        "показывает подготовленный пример.\n\n"
        "⚠️ **Ассистент не заменяет консультацию специалиста.**"
    )