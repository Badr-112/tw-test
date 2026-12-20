"""المحور 4: وكيل برمجي مصغّر، يشبه في فكرته Claude Code وCodex، لكنه في نحو 200 سطر.

ماذا يفعل:
  - يعمل داخل مجلد مشروع واحد فقط، ويرفض أي مسار خارجه.
  - يقرأ ملف AGENT.md في جذر المشروع إن وُجد (ذاكرة المشروع: الأوامر والقواعد).
  - أدواته: عرض الملفات، والبحث، والقراءة، والكتابة، والتعديل، وتنفيذ أوامر الطرفية.
  - كل أمر طرفية يحتاج موافقتك، إلا الأوامر الموجودة في قائمة السماح.

الاستخدام:
  mkdir demo && python 04_mini_coding_agent.py ./demo "أنشئ تطبيق Flask لقائمة مهام مع اختبارات pytest وشغّلها"

⚠️ ينفّذ أوامر حقيقية. استخدمه في مجلد تجريبي أو داخل حاوية Docker.
"""
import json
import subprocess
import sys
from pathlib import Path

import anthropic

MODEL = "claude-opus-5-5"
MAX_STEPS = 60
AUTO_ALLOW = ("pytest", "python -m pytest", "npm test", "git status", "git diff")  # أوامر اختبار وقراءة آمنة
SHELL_TRICKS = set(";&|`$<>\n")  # أي أمر فيه هذه الرموز يحتاج موافقة، حتى لو بدأ بأمر مسموح
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()


def safe_path(rel: str) -> Path:
    """يمنع الوكيل من الخروج من مجلد المشروع (مثل ../../etc/passwd)."""
    p = (ROOT / rel).resolve()
    if p != ROOT and ROOT not in p.parents:
        raise ValueError(f"المسار {rel} خارج مجلد المشروع")
    return p


# ---------------- الأدوات ----------------
def list_files(path: str = ".") -> str:
    base = safe_path(path)
    skip = {".git", "node_modules", ".venv", "__pycache__"}
    out = [str(p.relative_to(ROOT)) for p in base.rglob("*")
           if p.is_file() and not skip & set(p.relative_to(ROOT).parts)]
    return "\n".join(sorted(out)[:500]) or "(المجلد فارغ)"


def search(pattern: str) -> str:
    r = subprocess.run(["grep", "-rn", "--exclude-dir=.git", "--exclude-dir=node_modules", pattern, "."],
                       cwd=ROOT, capture_output=True, text=True)
    return r.stdout[:20000] or "لا نتائج"


def read_file(path: str) -> str:
    lines = safe_path(path).read_text(encoding="utf-8").splitlines()
    return "\n".join(f"{i + 1:4}| {line}" for i, line in enumerate(lines))  # أرقام الأسطر تساعد النموذج


def write_file(path: str, content: str) -> str:
    p = safe_path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return f"كُتب {path} ({len(content)} حرف)"


def edit_file(path: str, old_text: str, new_text: str) -> str:
    """تعديل جراحي: استبدال نص فريد. أرخص وأأمن من إعادة كتابة الملف كاملًا."""
    p = safe_path(path)
    text = p.read_text(encoding="utf-8")
    n = text.count(old_text)
    if n != 1:
        return f"خطأ: النص المطلوب استبداله موجود {n} مرة، ويجب أن يكون فريدًا. أضف سياقًا أكثر."
    p.write_text(text.replace(old_text, new_text), encoding="utf-8")
    return f"عُدّل {path}"


def run_command(command: str) -> str:
    auto = command.strip().startswith(AUTO_ALLOW) and not SHELL_TRICKS & set(command)
    if not auto:
        if input(f"\n⚠️  تنفيذ الأمر: {command}\n   موافق؟ (y/n): ").strip().lower() != "y":
            return "رفض المستخدم هذا الأمر. اقترح بديلًا أو اسأل المستخدم."
    try:
        r = subprocess.run(command, shell=True, cwd=ROOT, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return "انتهت المهلة (300 ثانية). لا تشغّل خوادم تعمل بلا توقف؛ استخدم الاختبارات بدلها."
    out = f"exit code: {r.returncode}\n--- stdout ---\n{r.stdout[-15000:]}\n--- stderr ---\n{r.stderr[-15000:]}"
    return out


FUNCS = {f.__name__: f for f in (list_files, search, read_file, write_file, edit_file, run_command)}


def tool(name: str, desc: str, props: dict, required: list[str]) -> dict:
    return {"name": name, "description": desc, "strict": True,
            "input_schema": {"type": "object", "properties": props, "required": required,
                             "additionalProperties": False}}


S = {"type": "string"}
TOOLS = [
    tool("list_files", "يعرض ملفات المشروع. ابدأ به لفهم بنية المشروع.", {"path": S}, ["path"]),
    tool("search", "يبحث عن نص أو تعبير نمطي في كل ملفات المشروع (grep).", {"pattern": S}, ["pattern"]),
    tool("read_file", "يقرأ ملفًا مع أرقام الأسطر. اقرأ الملف قبل تعديله.", {"path": S}, ["path"]),
    tool("write_file", "ينشئ ملفًا جديدًا أو يستبدل محتواه كاملًا. للملفات الموجودة فضّل edit_file.",
         {"path": S, "content": S}, ["path", "content"]),
    tool("edit_file", "يستبدل نصًا فريدًا داخل ملف موجود بنص جديد.",
         {"path": S, "old_text": S, "new_text": S}, ["path", "old_text", "new_text"]),
    tool("run_command", "ينفّذ أمر طرفية في جذر المشروع: تثبيت الحزم، وتشغيل الاختبارات، وgit. لا تشغّل خوادم تعمل بلا توقف.",
         {"command": S}, ["command"]),
]

SYSTEM = f"""أنت مهندس برمجيات خبير تعمل كوكيل مستقل داخل المشروع: {ROOT}
منهجية العمل:
1. افهم أولًا: اعرض الملفات واقرأ الملفات المهمة قبل أي تعديل.
2. خطط: اكتب خطة قصيرة مرقمة قبل البدء في المهام الكبيرة.
3. نفّذ بخطوات صغيرة، وبعد كل تغيير مهم شغّل الاختبارات أو الكود للتحقق.
4. إذا فشل شيء، اقرأ رسالة الخطأ كاملة وعالج السبب الجذري، لا العَرَض.
5. اكتب اختبارات للوظائف الجديدة.
6. في النهاية: راجع عملك كمراجع كود ناقد، ثم لخّص ما فعلته، وما تم اختباره، وما لم يُختبر أو بقي ناقصًا.
لا تدّعِ نجاح شيء لم تتحقق منه."""


def load_project_memory() -> str:
    mem = ROOT / "AGENT.md"
    return f"\n\n<project_memory>\n{mem.read_text(encoding='utf-8')}\n</project_memory>" if mem.exists() else ""


def main() -> None:
    task = sys.argv[2] if len(sys.argv) > 2 else input("المهمة: ")
    client = anthropic.Anthropic()
    messages: list = [{"role": "user", "content": task}]
    system = [{"type": "text", "text": SYSTEM + load_project_memory(),
               "cache_control": {"type": "ephemeral"}}]  # التخزين المؤقت يخفض تكلفة الحلقة الطويلة

    for step in range(1, MAX_STEPS + 1):
        with client.beta.messages.stream(
            model=MODEL, max_tokens=64000, system=system, tools=TOOLS, messages=messages,
            output_config={"effort": "high"},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
        ) as stream:
            response = stream.get_final_message()

        if response.stop_reason == "refusal":
            print("اعتذر النموذج عن متابعة المهمة.")
            return
        messages.append({"role": "assistant", "content": response.content})
        for b in response.content:
            if b.type == "text" and b.text.strip():
                print(f"\n🤖 {b.text}")
        if response.stop_reason != "tool_use":
            print(f"\n✅ انتهى بعد {step} خطوة.")
            return

        results = []
        for b in response.content:
            if b.type != "tool_use":
                continue
            print(f"  🔧 {b.name} {json.dumps(b.input, ensure_ascii=False)[:150]}")
            try:
                out, err = FUNCS[b.name](**b.input), False
            except Exception as exc:
                out, err = f"خطأ: {exc}", True
            results.append({"type": "tool_result", "tool_use_id": b.id, "content": out, "is_error": err})
        messages.append({"role": "user", "content": results})
    print("⏹ توقف: بلغ الحد الأقصى للخطوات.")


if __name__ == "__main__":
    main()
