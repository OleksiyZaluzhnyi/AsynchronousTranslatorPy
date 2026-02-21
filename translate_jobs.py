import asyncio
import time
import re
from googletrans import Translator, LANGUAGES


def CodeLang(lang: str) -> str | None:
    if not lang:
        return None

    lang = lang.strip().lower()

    # Якщо передано код
    if lang in LANGUAGES:
        return LANGUAGES[lang]

    # Якщо передано назву
    for code, name in LANGUAGES.items():
        if name.lower() == lang:
            return code

    return None


def LangDetect(txt: str) -> tuple[str, str, float]:
    async def _detect():
        translator = Translator()
        return await translator.detect(txt)

    detection = asyncio.run(_detect())

    lang_code = detection.lang
    confidence = detection.confidence
    lang_name = LANGUAGES.get(lang_code, "unknown")

    return lang_name, lang_code, confidence


def TransLate(text: str, lang: str) -> str:
    code = CodeLang(lang)
    if not code:
        return "❌ Помилка: невідома мова перекладу"

    async def _translate():
        translator = Translator()
        result = await translator.translate(text, dest=code)
        return result.text

    try:
        return asyncio.run(_translate())
    except Exception as e:
        return f"❌ Помилка перекладу: {e}"
    

def read_text(filename: str) -> str:
    with open(filename, "r", encoding="utf-8") as f:
        return f.read()
    

def split_sentences(text: str) -> list[str]:
    return re.split(r'(?<=[.!?])\s+', text.strip())


def sync_translate(txt: str, target_lang: str):
    start = time.perf_counter()

    lang_name, lang_code, confidence = LangDetect(txt)
    translated = TransLate(txt, target_lang)

    elapsed = time.perf_counter() - start
    return lang_name, lang_code, confidence, translated, elapsed


async def async_process_sentence(sentence: str, target_lang: str):
    lang_name, lang_code, confidence = await asyncio.to_thread(LangDetect, sentence)
    translated = await asyncio.to_thread(TransLate, sentence, target_lang)
    return translated


async def async_translate(sentences: list[str], target_lang: str):
    start = time.perf_counter()

    tasks = [
        async_process_sentence(sentence, target_lang)
        for sentence in sentences
    ]

    results = await asyncio.gather(*tasks)
    elapsed = time.perf_counter() - start

    return " ".join(results), elapsed


def main():
    filename = "Steve_Jobs.txt"
    target_language = "Hindi"

    try:
        txt = read_text(filename)
    except Exception as e:
        print(f"❌ Помилка читання файлу: {e}")
        return

    sentences = split_sentences(txt)

    print(f"Файл: {filename}")
    print(f"Кількість символів: {len(txt)}")
    print(f"Кількість речень: {len(sentences)}")

    # ===== SYNC MODE =====
    lang_name, lang_code, confidence, translated, t_sync = sync_translate(
        txt, target_language
    )

    print("\nМова оригіналу:", lang_name)
    print("Код мови:", lang_code)
    print("Confidence:", confidence)

    print("\nОригінальний текст:\n", txt)

    print("\nМова перекладу:", CodeLang(target_language))
    print("Код перекладу:", CodeLang(target_language))

    print("\n================ SYNC MODE ================")
    print("\nПереклад:\n")
    print(translated)
    print(f"\n⏱ Час (синхронно): {t_sync:.3f} сек")

    # ===== ASYNC MODE =====
    translated_async, t_async = asyncio.run(
        async_translate(sentences, target_language)
    )

    print("\n================ ASYNC MODE ================")
    print("\nПереклад (асинхронно):\n")
    print(translated_async)
    print(f"\n⏱ Час (асинхронно): {t_async:.3f} сек")


if __name__ == "__main__":
    main()