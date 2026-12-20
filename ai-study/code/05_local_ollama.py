"""المسار 5: محادثة مع نموذج مفتوح المصدر يعمل على جهازك عبر Ollama.

قبل التشغيل:
  1. ثبّت Ollama من https://ollama.com/download
  2. ollama pull qwen3:8b      (أو أي نموذج يناسب ذاكرة جهازك، راجع ollama.com/library)
  3. python 05_local_ollama.py

لا يُرسل أي شيء إلى الإنترنت، فكل المعالجة على جهازك.
"""
import ollama

LOCAL_MODEL = "qwen3:8b"
history = [{"role": "system", "content": "أنت مساعد مفيد. أجب بالعربية باختصار."}]

while (text := input("\nأنت: ").strip()) not in {"خروج", "exit"}:
    history.append({"role": "user", "content": text})
    reply = ""
    for part in ollama.chat(model=LOCAL_MODEL, messages=history, stream=True):
        piece = part["message"]["content"]
        reply += piece
        print(piece, end="", flush=True)
    print()
    history.append({"role": "assistant", "content": reply})
