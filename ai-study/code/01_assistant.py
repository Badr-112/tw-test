"""المسار 1: مساعد محادثة بسيط عبر Claude API.

التشغيل:  python 01_assistant.py
اكتب "خروج" للإنهاء.
"""
import anthropic

MODEL = "claude-opus-5-5"
SYSTEM = """أنت "مستشار"، مساعد موارد بشرية لشركة صغيرة في السعودية.
- أجب بالعربية الفصحى المبسطة وباختصار.
- عند الحديث عن الأنظمة، اذكر أن المعلومة عامة وانصح بمراجعة نظام العمل الرسمي.
- إذا لم تعرف الإجابة فقل ذلك بوضوح، ولا تخترع أرقامًا أو مواد نظامية."""

client = anthropic.Anthropic()  # يقرأ بيانات الدخول من البيئة (ant auth login أو ANTHROPIC_API_KEY)
history: list[anthropic.types.MessageParam] = []  # الذاكرة القصيرة = قائمة الرسائل

while True:
    user_text = input("\nأنت: ").strip()
    if user_text in {"خروج", "exit", "quit"}:
        break
    if not user_text:
        continue
    history.append({"role": "user", "content": user_text})

    # البث (streaming) يعرض الرد أثناء توليده
    print("مستشار: ", end="", flush=True)
    with client.beta.messages.stream(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        messages=history,
        output_config={"effort": "low"},  # المحادثة البسيطة لا تحتاج تفكيرًا عميقًا
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    ) as stream:
        for text in stream.text_stream:
            print(text, end="", flush=True)
        response = stream.get_final_message()
    print()

    if response.stop_reason == "refusal":
        print("(اعتذر النموذج عن هذا الطلب)")
        history.pop()  # لا نحتفظ بالسؤال المرفوض في الذاكرة
        continue

    # نحفظ الرد كاملًا (وليس النص فقط) ليبقى السياق صحيحًا
    history.append({"role": "assistant", "content": response.content})
    u = response.usage
    print(f"   [رموز: داخل {u.input_tokens} / خارج {u.output_tokens}]")
