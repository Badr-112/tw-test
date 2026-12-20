"""المسار 3: نظام RAG يجيب من مستنداتك مع ذكر المصدر.

الاستخدام:
  python 03_rag.py index ./my_docs      # فهرسة مجلد (txt / md / pdf)
  python 03_rag.py ask                  # طرح أسئلة

الفهرس يُحفظ محليًا في ./rag_db. نموذج التضمين يعمل على جهازك مجانًا ويدعم العربية.
"""
import re
import sys
from pathlib import Path

import anthropic
import chromadb
from chromadb.utils import embedding_functions

MODEL = "claude-opus-5-5"
EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"  # متعدد اللغات وخفيف
CHUNK_CHARS, OVERLAP = 1500, 200
TOP_K = 6

db = chromadb.PersistentClient(path="./rag_db")
collection = db.get_or_create_collection(
    "docs",
    embedding_function=embedding_functions.SentenceTransformerEmbeddingFunction(model_name=EMBED_MODEL),
)


def normalize_ar(text: str) -> str:
    """تطبيع العربية: إزالة التشكيل والتطويل وتوحيد الهمزات، فيتحسن البحث."""
    text = re.sub(r"[\u064B-\u0652\u0640]", "", text)  # التشكيل والتطويل
    text = re.sub(r"[إأآ]", "ا", text)
    return text.replace("ى", "ي").replace("ة", "ه")


def read_file(path: Path) -> list[tuple[str, str]]:
    """يعيد قائمة (النص، وصف الموقع). ملفات PDF تُقرأ صفحة بصفحة لنحفظ رقم الصفحة."""
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        return [(p.extract_text() or "", f"صفحة {i + 1}") for i, p in enumerate(PdfReader(path).pages)]
    return [(path.read_text(encoding="utf-8", errors="ignore"), "")]


def chunk(text: str) -> list[str]:
    """تقطيع بتداخل، مع محاولة القطع عند نهاية فقرة."""
    chunks, start = [], 0
    while start < len(text):
        end = min(start + CHUNK_CHARS, len(text))
        cut = text.rfind("\n\n", start + CHUNK_CHARS // 2, end)
        if cut != -1 and end < len(text):
            end = cut
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - OVERLAP, start + 1)
    return [c for c in chunks if c]


def index(folder: str) -> None:
    files = [p for p in Path(folder).rglob("*") if p.suffix.lower() in {".txt", ".md", ".pdf"}]
    for path in files:
        for page_text, loc in read_file(path):
            for i, c in enumerate(chunk(page_text)):
                source = f"{path.name} {loc}".strip()
                collection.upsert(
                    ids=[f"{path}:{loc}:{i}"],
                    documents=[normalize_ar(c)],          # النسخة المطبَّعة للبحث
                    metadatas=[{"source": source, "original": c}],  # والنسخة الأصلية للعرض
                )
        print(f"✔ {path}")
    print(f"تمت الفهرسة. عدد الأجزاء: {collection.count()}")


def ask(question: str, client: anthropic.Anthropic) -> str:
    hits = collection.query(query_texts=[normalize_ar(question)], n_results=TOP_K)
    context = "\n\n".join(
        f'<doc source="{m["source"]}">\n{m["original"]}\n</doc>' for m in hits["metadatas"][0]
    )
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=(
            "أجب عن سؤال المستخدم من المستندات المرفقة فقط. بعد كل معلومة اذكر مصدرها بين قوسين [اسم الملف، الصفحة]. "
            "إذا لم تكن الإجابة في المستندات فقل: لا تتوفر هذه المعلومة في المستندات. لا تستخدم معرفتك العامة."
        ),
        messages=[{"role": "user", "content": f"<documents>\n{context}\n</documents>\n\nالسؤال: {question}"}],
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason == "refusal":
        return "(اعتذر النموذج عن هذا الطلب)"
    return "".join(b.text for b in response.content if b.type == "text")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "index":
        index(sys.argv[2])
    elif len(sys.argv) >= 2 and sys.argv[1] == "ask":
        client = anthropic.Anthropic()
        while (q := input("\nسؤالك (أو خروج): ").strip()) not in {"خروج", "exit"}:
            print("\n" + ask(q, client))
    else:
        print(__doc__)
