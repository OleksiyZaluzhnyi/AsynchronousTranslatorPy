import asyncio
import time
import re
from googletrans import Translator, LANGUAGES

def get_language_name(code: str) -> str:
    """Повертає назву мови за кодом"""
    return LANGUAGES.get(code, "unknown")

def get_language_code(name: str) -> str | None:
    """Повертає код мови за назвою"""
    name = name.strip().lower()
    for code, lang_name in LANGUAGES.items():
        if lang_name.lower() == name:
            return code
    return None

async def LangDetect(txt: str, translator: Translator) -> tuple[str, str, float]:
    """Асинхронне визначення мови"""
    detection = await translator.detect(txt)
    return get_language_name(detection.lang), detection.lang, detection.confidence

async def TransLate(text: str, dest_lang: str, translator: Translator) -> str:
    """Асинхронний переклад"""
    code = get_language_code(dest_lang) or dest_lang
    if not code:
        return "❌ Помилка: невідома мова перекладу"
    try:
        result = await translator.translate(text, dest=code)
        return result.text
    except Exception as e:
        return f"❌ Помилка перекладу: {e}"

def read_text(filename: str) -> str:
    """Читає вміст файлу"""
    with open(filename, "r", encoding="utf-8") as f:
        return f.read()

def split_sentences(text: str) -> list[str]:
    """Розбиває текст на речення"""
    return re.split(r'(?<=[.!?])\s+', text.strip())

def sync_translate(txt: str, sentences: list[str], target_lang: str):
    start = time.perf_counter()

    async def _translate():
        async with Translator() as translator:
            # Визначаємо мову за всім текстом
            lang_name, lang_code, confidence = await LangDetect(txt, translator)
            
            # Перекладаємо ПОСЛІДОВНО кожне речення
            results = []
            for s in sentences:
                res = await TransLate(s, target_lang, translator)
                results.append(res)
                
            return lang_name, lang_code, confidence, " ".join(results)

    lang_name, lang_code, confidence, translated = asyncio.run(_translate())
    elapsed = time.perf_counter() - start
    return lang_name, lang_code, confidence, translated, elapsed


async def async_process_sentence(sentence: str, target_lang: str, translator: Translator, sem: asyncio.Semaphore):
    async with sem:
        return await TransLate(sentence, target_lang, translator)


async def async_translate(sentences: list[str], target_lang: str):
    start = time.perf_counter()
    # Обмежуємо до 10 одночасних запитів, щоб Google не заблокував IP
    sem = asyncio.Semaphore(10) 
    
    async with Translator() as translator:
        tasks = [async_process_sentence(s, target_lang, translator, sem) for s in sentences]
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

    # Тепер передаємо sentences для коректного порівняння (послідовно)
    lang_name, lang_code, confidence, translated, t_sync = sync_translate(txt, sentences, target_language)

    print("\nМова оригіналу:", lang_name)
    print("Код мови:", lang_code)
    print("Confidence:", confidence)

    print("\nОригінальний текст:\n", txt)

    target_code = get_language_code(target_language) or target_language
    print("\nМова перекладу:", get_language_name(target_code))
    print("Код перекладу:", target_code)

    print("\n================ ПОСЛІДОВНИЙ (СИНХРОННИЙ) РЕЖИМ ================")
    print("\nПереклад:\n")
    print(translated)
    print(f"\n⏱ Час (послідовно): {t_sync:.3f} сек")

    translated_async, t_async = asyncio.run(async_translate(sentences, target_language))

    print("\n================ АСИНХРОННИЙ РЕЖИМ ================")
    print("\nПереклад (асинхронно):\n")
    print(translated_async)
    print(f"\n⏱ Час (асинхронно): {t_async:.3f} сек")


if __name__ == "__main__":
    main()