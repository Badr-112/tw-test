"""المسار 2: وكيل موارد بشرية ينفّذ مهامًا عبر أدوات.

يوضح هذا المثال حلقة الوكيل (Agent Loop) يدويًا لترى كل خطوة:
النموذج يطلب أداة ← برنامجنا ينفّذها ← نعيد النتيجة ← يكرر حتى ينتهي.
العمليات التي تغيّر البيانات تحتاج موافقتك (Human-in-the-loop).

جرّب:  "كم صافي راتب سارة لشهر 2026-11؟ ثم سجّل لها إجازة 3 أيام من 2026-12-28"
"""
import json

import anthropic

MODEL = "claude-opus-5-5"

# ---------- "قاعدة بيانات" وهمية للتجربة ----------
EMPLOYEES = {
    "E001": {"name": "سارة أحمد", "dept": "المالية", "base": 12000, "housing": 3000, "transport": 800},
    "E002": {"name": "خالد العتيبي", "dept": "التقنية", "base": 15000, "housing": 3750, "transport": 1000},
    "E003": {"name": "نورة القحطاني", "dept": "الموارد البشرية", "base": 10000, "housing": 2500, "transport": 700},
}
LEAVES: list[dict] = []

# ---------- تنفيذ الأدوات (هذا كودك أنت، وليس النموذج) ----------
def find_employee(query: str) -> dict:
    hits = [{"id": k, **v} for k, v in EMPLOYEES.items() if query in v["name"] or query == k]
    return {"results": hits} if hits else {"error": f"لا يوجد موظف يطابق '{query}'. جرّب جزءًا من الاسم."}


def calculate_salary(employee_id: str, month: str) -> dict:
    e = EMPLOYEES.get(employee_id)
    if not e:
        return {"error": f"رقم الموظف {employee_id} غير موجود. استخدم find_employee أولًا."}
    gross = e["base"] + e["housing"] + e["transport"]
    gosi = round((e["base"] + e["housing"]) * 0.0975, 2)  # نسبة توضيحية فقط لاشتراك التأمينات
    return {"month": month, "gross": gross, "gosi_deduction": gosi, "net": round(gross - gosi, 2),
            "note": "الأرقام توضيحية لأغراض التعلم"}


def record_leave(employee_id: str, start_date: str, days: int) -> dict:
    if employee_id not in EMPLOYEES:
        return {"error": f"رقم الموظف {employee_id} غير موجود."}
    LEAVES.append({"employee_id": employee_id, "start": start_date, "days": days})
    return {"status": "تم التسجيل", "leave": LEAVES[-1]}


TOOL_FUNCS = {"find_employee": find_employee, "calculate_salary": calculate_salary, "record_leave": record_leave}
WRITE_TOOLS = {"record_leave"}  # أدوات تغيّر البيانات، فتحتاج موافقة

# ---------- تعريف الأدوات للنموذج: الوصف هو ما يقرأه النموذج ليقرر ----------
TOOLS = [
    {
        "name": "find_employee",
        "description": "يبحث عن موظف بالاسم (أو جزء منه) أو بالرقم ويعيد رقمه وقسمه. استخدمه أولًا عندما يذكر المستخدم اسم موظف.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "اسم أو جزء من الاسم أو رقم الموظف"}},
            "required": ["query"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "calculate_salary",
        "description": "يحسب إجمالي وصافي الراتب الشهري لموظف بعد خصم التأمينات. يحتاج رقم الموظف (مثل E001).",
        "input_schema": {
            "type": "object",
            "properties": {
                "employee_id": {"type": "string"},
                "month": {"type": "string", "description": "بصيغة YYYY-MM"},
            },
            "required": ["employee_id", "month"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "name": "record_leave",
        "description": "يسجّل إجازة لموظف. عملية كتابة: لا تستخدمه إلا إذا طلب المستخدم التسجيل صراحة.",
        "input_schema": {
            "type": "object",
            "properties": {
                "employee_id": {"type": "string"},
                "start_date": {"type": "string", "description": "YYYY-MM-DD"},
                "days": {"type": "integer"},
            },
            "required": ["employee_id", "start_date", "days"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]

SYSTEM = "أنت وكيل موارد بشرية. استخدم الأدوات للحصول على البيانات ولا تخمّن الأرقام. أجب بالعربية باختصار."


def run_tool(name: str, args: dict) -> tuple[str, bool]:
    """ينفّذ أداة ويعيد (النتيجة كنص, هل حدث خطأ)."""
    if name in WRITE_TOOLS:
        ok = input(f"\n⚠️  الوكيل يريد تنفيذ {name} {json.dumps(args, ensure_ascii=False)}. موافق؟ (y/n): ")
        if ok.strip().lower() != "y":
            return "رفض المستخدم تنفيذ هذه العملية.", True
    try:
        result = TOOL_FUNCS[name](**args)
    except Exception as exc:  # نعيد الخطأ للنموذج ليتصرف بدل أن يتوقف البرنامج
        return f"خطأ في التنفيذ: {exc}", True
    return json.dumps(result, ensure_ascii=False), "error" in result


def run_agent(task: str, client: anthropic.Anthropic, max_steps: int = 15) -> str:
    messages: list = [{"role": "user", "content": task}]
    for step in range(max_steps):  # حد أقصى للخطوات حتى لا يدور الوكيل إلى ما لا نهاية
        response = client.beta.messages.create(
            model=MODEL,
            max_tokens=16000,
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
        )
        if response.stop_reason == "refusal":
            return "(اعتذر النموذج عن تنفيذ هذا الطلب)"
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"  🔧 الخطوة {step + 1}: {block.name}({json.dumps(block.input, ensure_ascii=False)})")
                output, is_error = run_tool(block.name, block.input)
                print(f"     ← {output[:200]}")
                tool_results.append({"type": "tool_result", "tool_use_id": block.id,
                                     "content": output, "is_error": is_error})
        # كل نتائج الأدوات تُرسل معًا في رسالة واحدة
        messages.append({"role": "user", "content": tool_results})
    return "توقف الوكيل: تجاوز الحد الأقصى للخطوات."


if __name__ == "__main__":
    client = anthropic.Anthropic()
    while (task := input("\nالمهمة (أو خروج): ").strip()) not in {"خروج", "exit"}:
        print("\n✅", run_agent(task, client))
