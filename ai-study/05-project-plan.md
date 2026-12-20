# المحور الخامس: خطة بناء مشروعك الخاص

## 1. الاسم والفكرة

### الاسم: **«بَنّاء» (Bannaa)**
مساعد ذكاء اصطناعي شخصي ومهني **تملكه أنت**: يتذكرك، ويقرأ مستنداتك، وينفّذ مهامك، ويبرمج تطبيقات صغيرة ومتوسطة، ويدير مشاريعك. وقابل للتحول لاحقًا إلى منتج تجاري للشركات الصغيرة والمتوسطة في المنطقة العربية.

### لماذا هذه الفكرة؟
- **تبنيها لنفسك أولًا**، فأنت أول مستخدم، وتعرف بالضبط ما يحتاج تحسينًا.
- كل مرحلة منها **مسار تعليمي** من المحور الثالث (API ← RAG ← وكيل ← وكيل برمجي).
- **قابلة للتجارة:** نسخة "بَنّاء للأعمال" لشركة معينة (موارد بشرية، أو عقارات، أو عيادات) مع بياناتها وأدواتها.

### المزايا حسب المراحل
| المرحلة | الميزة |
|---|---|
| 1 | محادثة بالعربية مع ذاكرة للمحادثات، واختيار النموذج |
| 2 | "مكتبتي": ارفع ملفات PDF/Word واسأل عنها مع المصادر (RAG) |
| 3 | أدوات: بحث في الويب، وتقويم Google، وبريد، وملاحظات، ومهام. بموافقتك على العمليات الحساسة |
| 4 | ذاكرة طويلة: يتذكر تفضيلاتك ومشاريعك وقراراتك |
| 5 | "الورشة": وكيل برمجي يبني تطبيقات داخل حاويات معزولة ويرفعها إلى GitHub |
| 6 | الوكلاء المجدولون: تقارير صباحية، ومراقبة، ومهام دورية |
| 7 | (تجاري) مساحات عمل متعددة للشركات، وصلاحيات، وفوترة |

---

## 2. المعمارية التقنية

```
┌──────────────────────── الواجهة الأمامية (Frontend) ─────────────────────────┐
│  Next.js (React + TypeScript) · Tailwind + shadcn/ui · دعم RTL كامل            │
│  صفحات: المحادثة · المكتبة · المهام · الورشة · الإعدادات                         │
│  البث المباشر للردود عبر SSE                                                   │
└──────────────────────────────────┬───────────────────────────────────────────┘
                                   │ HTTPS + JWT
┌──────────────────────── الواجهة الخلفية (Backend) ───────────────────────────┐
│  FastAPI (Python)                                                             │
│  ├─ /chat        حلقة الوكيل + البث                                            │
│  ├─ /documents   رفع وفهرسة                                                    │
│  ├─ /memory      عرض/تعديل/حذف الذكريات                                        │
│  ├─ /tasks       مهام الوكيل البرمجي                                            │
│  ├─ LLM Gateway  طبقة توحيد النماذج (Claude / GPT / Gemini / Ollama)            │
│  ├─ Tool Registry سجل الأدوات + الصلاحيات + خوادم MCP                           │
│  └─ Memory Service استخراج واسترجاع الذاكرة                                     │
└───────┬──────────────────┬───────────────────┬───────────────────┬───────────┘
        │                  │                   │                   │
┌───────▼──────┐  ┌────────▼───────┐  ┌────────▼────────┐  ┌───────▼──────────┐
│ PostgreSQL   │  │ Redis          │  │ تخزين الملفات   │  │ Worker (Celery/  │
│ + pgvector   │  │ طابور + تخزين  │  │ S3 / Supabase   │  │ arq) + Docker    │
│ (Supabase)   │  │ مؤقت + حدود    │  │ Storage / R2    │  │ حاويات الوكيل     │
└──────────────┘  └────────────────┘  └─────────────────┘  └──────────────────┘
                                                               │
                                              ┌────────────────▼───────────────┐
                                              │ المراقبة: Langfuse (تتبع الطلبات  │
                                              │ والتكلفة) + Sentry (الأخطاء)      │
                                              └────────────────────────────────┘
```

### لماذا هذه الاختيارات؟
| الاختيار | السبب | البديل |
|---|---|---|
| **Python + FastAPI** للخلفية | كل مكتبات الذكاء الاصطناعي بـ Python أولًا، وFastAPI سريع ويولّد توثيق API تلقائيًا | Node.js + Hono/Express |
| **Next.js** للواجهة | الأكثر انتشارًا، والوكلاء البرمجيون يتقنونه جدًا (مهم لأنك ستستعين بهم) | Vite + React |
| **PostgreSQL + pgvector** | قاعدة واحدة للبيانات والمتجهات، فلا تحتاج خدمة إضافية حتى ملايين الأجزاء | Qdrant منفصل عند الحجم الكبير |
| **Supabase** | PostgreSQL مُدار + تسجيل دخول + تخزين ملفات + pgvector، بخطة مجانية للبداية | Neon + Clerk + S3 |
| **Redis + Worker** | المهام الطويلة (الفهرسة، والوكيل البرمجي) لا يجب أن تعمل داخل طلب HTTP | Inngest أو Trigger.dev |
| **Docker** للوكيل البرمجي | العزل الأمني | E2B أو Daytona (خدمة مُدارة) |

---

## 3. قاعدة البيانات (المخطط الأساسي)

```sql
create extension if not exists vector;

-- المستخدمون تديرهم Supabase Auth (جدول auth.users)

create table conversations (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  title text,
  model text not null default 'claude-opus-5-5',
  created_at timestamptz default now()
);

create table messages (
  id bigserial primary key,
  conversation_id uuid not null references conversations(id) on delete cascade,
  role text not null check (role in ('user','assistant','tool')),
  content jsonb not null,                -- نحفظ كتل المحتوى كاملة (نص، أدوات، نتائج)
  input_tokens int, output_tokens int, cost_usd numeric(10,6),
  created_at timestamptz default now()
);

create table documents (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  filename text not null, storage_path text not null,
  status text not null default 'pending',  -- pending / indexing / ready / failed
  created_at timestamptz default now()
);

create table chunks (
  id bigserial primary key,
  document_id uuid not null references documents(id) on delete cascade,
  user_id uuid not null,
  content text not null, location text,    -- رقم الصفحة أو العنوان
  embedding vector(1024),                  -- يطابق أبعاد نموذج التضمين الذي تختاره
  fts tsvector generated always as (to_tsvector('simple', content)) stored  -- للبحث الهجين
);
create index on chunks using hnsw (embedding vector_cosine_ops);
create index on chunks using gin (fts);

create table memories (
  id bigserial primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  kind text not null check (kind in ('fact','preference','project','lesson')),
  content text not null,
  embedding vector(1024),
  source_conversation uuid references conversations(id) on delete set null,
  importance smallint default 3,
  created_at timestamptz default now(), last_used_at timestamptz
);

create table agent_tasks (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  prompt text not null,
  status text not null default 'queued',   -- queued/running/waiting_approval/done/failed
  repo_url text, branch text,
  budget_usd numeric(8,2) default 5, spent_usd numeric(8,2) default 0,
  log jsonb default '[]', created_at timestamptz default now()
);

create table tool_audit (                   -- سجل تدقيق لكل أداة نُفّذت
  id bigserial primary key, user_id uuid, tool text, input jsonb,
  approved_by text, result_summary text, created_at timestamptz default now()
);

-- أمان على مستوى الصفوف: كل مستخدم يرى بياناته فقط
alter table conversations enable row level security;
create policy own_rows on conversations using (user_id = auth.uid());
-- كرر الشيء نفسه لبقية الجداول
```

---

## 4. ربط نماذج الذكاء الاصطناعي (LLM Gateway)

```python
# backend/llm/gateway.py: فكرة الطبقة الموحّدة
ROLES = {                       # يُقرأ من ملف إعدادات، ويُعدَّل دون تغيير الكود
    "chat":      {"provider": "anthropic", "model": "claude-opus-5-5", "effort": "medium"},
    "planner":   {"provider": "anthropic", "model": "claude-opus-5-5", "effort": "high"},
    "summarize": {"provider": "anthropic", "model": "claude-haiku-5-5"},
    "private":   {"provider": "ollama",    "model": "qwen3:8b"},   # بيانات حساسة لا تغادر الخادم
}
def complete(role: str, messages, tools=None, stream=False): ...
```
- **كل طلب يُسجَّل:** النموذج، والرموز، والتكلفة، والزمن. هذا أساس التحكم في الفاتورة.
- **حد إنفاق** يومي لكل مستخدم.
- **التخزين المؤقت للتعليمات** مفعّل دائمًا للتعليمات الثابتة الطويلة.
- **تفعيل النماذج الاحتياطية** للتعامل مع الرفض أو تعطل المزود.

---

## 5. نظام الذاكرة

```
بعد كل محادثة (مهمة في الخلفية، بنموذج رخيص):
   "استخرج من هذه المحادثة الحقائق والتفضيلات والقرارات التي تستحق التذكر، بصيغة JSON"
   ← قارن بالذكريات الموجودة (تحديث بدل تكرار) ← احفظ مع embedding

قبل كل رد:
   ← ابحث في memories عن أقرب 5–10 ذكريات للرسالة الحالية
   ← + ذكريات "دائمة" (اسمك، ولغتك، ومشاريعك الحالية)
   ← أضفها إلى تعليمات النظام داخل <memory>…</memory>
```
**صفحة "ذاكرتي"** في الواجهة: ترى فيها كل ما يتذكره المساعد عنك، وتعدّله أو تحذفه. هذا مهم للثقة وللخصوصية.

---

## 6. نظام الوكلاء والأدوات

| الأداة | النوع | الصلاحية |
|---|---|---|
| `search_documents` | قراءة (RAG) | تلقائي |
| `search_memory` / `save_memory` | قراءة/كتابة ذاتية | تلقائي، مع عرض إشعار |
| `web_search` / `web_fetch` | قراءة | تلقائي (أداة خادم من المزود) |
| `calendar_list` / `calendar_create` | قراءة / كتابة | قراءة تلقائية · إنشاء بموافقة |
| `send_email` | كتابة خارجية | **موافقة دائمًا** |
| `run_code` | تنفيذ | داخل حاوية معزولة فقط |
| `coding_task` | إطلاق وكيل برمجي | ينشئ `agent_task` بميزانية، والنتيجة PR |
| خوادم **MCP** | أي خدمة | كل خادم له مستوى صلاحية في الإعدادات |

**الوكلاء:**
- **الوكيل الرئيسي (المحادثة):** حلقة الأدوات العادية.
- **وكيل الفهرسة:** في الخلفية لكل مستند جديد.
- **وكيل الورشة (البرمجة):** في Worker منفصل، داخل حاوية Docker لكل مهمة: `git clone` ← العمل على فرع ← الاختبارات ← push ← PR. ابنِه أولًا بمحرك المثال المصغّر، ثم انتقل إلى Claude Agent SDK أو Managed Agents.
- **وكيل المراجعة:** يراجع كل PR من الورشة قبل عرضه عليك.

---

## 7. الأمان والصلاحيات

| التهديد | الحماية |
|---|---|
| تسريب مفاتيح API | متغيرات بيئة على الخادم فقط، ولا تصل إلى المتصفح أبدًا · فحص gitleaks في CI |
| مستخدم يرى بيانات غيره | RLS في PostgreSQL + التحقق من `user_id` في كل endpoint + اختبارات تحاول ذلك صراحة |
| **حقن التعليمات (Prompt Injection)** من مستند أو صفحة ويب | محتوى المستندات والويب داخل وسوم `<document>` مع تعليمات بأنه بيانات لا أوامر · العمليات الحساسة تحتاج موافقتك دائمًا مهما "طلب" النص · لا تجمع في جلسة واحدة بين بيانات خاصة + محتوى غير موثوق + قدرة إرسال خارجي دون موافقة |
| الوكيل البرمجي يخرّب أو يسرّب | حاوية معزولة، وشبكة مقيّدة، ولا مفاتيح إنتاج، وميزانية، ومهلة، وPR بدل الدفع المباشر |
| فاتورة مفاجئة | حد إنفاق يومي وشهري لكل مستخدم + تنبيهات + حدود الإنفاق في لوحة المزود |
| إساءة الاستخدام (للنسخة التجارية) | تحديد معدل الطلبات (Rate limiting) في Redis، وشروط استخدام، وسجل تدقيق |
| البيانات الشخصية (نظام حماية البيانات الشخصية PDPL في السعودية) | اعرف أين تُخزَّن البيانات، وراجع شروط معالجة البيانات لدى مزودي النماذج، وخيار النموذج المحلي للبيانات الحساسة، وإمكانية حذف كل بيانات المستخدم |

📖 [OWASP LLM Top 10](https://genai.owasp.org/llm-top-10/) · [Supabase RLS](https://supabase.com/docs/guides/database/postgres/row-level-security) · [Mitigating prompt injection — Anthropic](https://docs.claude.com/en/docs/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks) · [نظام حماية البيانات الشخصية — سدايا](https://sdaia.gov.sa/)

---

## 8. الاستضافة والتكاليف (تقديرات شهرية تقريبية)

| البند | مرحلة التجربة (أنت فقط) | مرحلة أولى (≈100 مستخدم نشط) | ملاحظات |
|---|---|---|---|
| الواجهة (Vercel أو Cloudflare Pages) | 0$ | 0–20$ | |
| الخلفية + Worker (Railway، أو Render، أو Fly.io، أو VPS من Hetzner) | 5–10$ | 25–80$ | VPS بـ 10–20$ يكفي كثيرًا في البداية |
| Supabase (قاعدة + Auth + تخزين) | 0$ | 25$ | الخطة المجانية تكفي للتجربة |
| Redis (Upstash أو على VPS) | 0$ | 0–10$ | |
| **استخدام نماذج الذكاء الاصطناعي** | **5–30$** | **150–1,500$** | **البند الأكبر والأكثر تغيرًا**: يعتمد على النموذج، وطول السياق، والتخزين المؤقت، وكثافة الوكيل البرمجي |
| المراقبة (Langfuse و Sentry: الخطط المجانية) | 0$ | 0–30$ | |
| النطاق (الدومين) | ~1$ | ~1$ | |
| **الإجمالي التقريبي** | **10–40$** | **200–1,700$** | |

**قواعد ضبط التكلفة:** نموذج رخيص للمهام البسيطة، وتخزين مؤقت للتعليمات، واختصار السياق، و**Batch API** للمهام غير العاجلة (خصم كبير)، وقياس "التكلفة لكل مهمة مكتملة" لا لكل طلب.

**تسعير النسخة التجارية (مثال):** اشتراك 15–30$ لكل مستخدم شهريًا مع حد استخدام، أو باقة شركات. تأكد أن متوسط تكلفة النموذج لكل مستخدم أقل من 30–40% من الاشتراك.

---

## 9. مراحل التطوير والاختبار

> كل مرحلة تنتهي بشيء **يعمل وتستخدمه فعلًا**. الأزمنة تقديرية لشخص يتعلم ويستعين بوكلاء البرمجة.

| المرحلة | المدة | المخرجات | معيار الانتقال (الاختبار) |
|---|---|---|---|
| **0. الأساسيات** | 2–4 أسابيع | Python، وGit، وطرفية، وتشغيل أمثلة `code/` | تشغّل الأمثلة الخمسة وتعدّلها بنفسك |
| **1. المحادثة** | أسبوعان | FastAPI + Next.js + Supabase Auth + محادثة ببث مباشر + حفظ المحادثات + عدّاد تكلفة | تستخدمه يوميًا بدل التطبيقات الجاهزة لأسبوع |
| **2. المكتبة (RAG)** | 2–3 أسابيع | رفع ملفات، وفهرسة في الخلفية، وبحث هجين، وإجابات بمصادر | مجموعة تقييم من 30 سؤالًا على مستنداتك: دقة ≥ 85% |
| **3. الأدوات** | أسبوعان | سجل أدوات، وموافقات، وبحث ويب، وتقويم، وMCP | 20 مهمة اختبار: تنفذ صحيحًا، ولا تنفذ أي عملية حساسة دون موافقة |
| **4. الذاكرة** | أسبوعان | استخراج واسترجاع، وصفحة "ذاكرتي" | بعد أسبوعين من الاستخدام: يتذكر التفضيلات المهمة، ولا "ذكريات" خاطئة غير قابلة للتصحيح |
| **5. الورشة (وكيل البرمجة)** | 4–6 أسابيع | Worker + Docker + Git/PR + وكيل مراجعة + ميزانيات | مجموعة تقييم من 15 مهمة برمجية: نجاح ≥ 60% دون تدخل، و100% دون أي تجاوز للعزل |
| **6. الأتمتة** | أسبوعان | مهام مجدولة، وإشعارات | تقرير يومي يعمل أسبوعين دون تعطل |
| **7. التجاري (اختياري)** | مستمر | مساحات عمل، وفوترة (Stripe أو Moyasar أو Tap)، وصفحة هبوط، و5 عملاء تجريبيين | أول عميل يدفع |

### استراتيجية الاختبار في كل مرحلة
- **اختبارات تقليدية:** pytest للخلفية، وPlaywright للواجهة، وتشغيلها في **GitHub Actions** مع كل commit.
- **تقييمات الذكاء الاصطناعي (Evals):** مجموعة أسئلة ومهام ثابتة لكل ميزة، مع تصحيح آلي (مقارنة، أو نموذج كمقيِّم، أو اختبارات كود). تُشغَّل قبل أي تغيير في التعليمات أو النموذج.
- **اختبارات أمان:** محاولات حقن تعليمات معروفة، ومحاولة الوصول لبيانات مستخدم آخر، ومحاولة خروج الوكيل من الحاوية.
- **المراقبة بعد النشر:** Langfuse لكل محادثة، وتقييم المستخدم (👍/👎)، ومراجعة أسبوعية لأسوأ 20 محادثة.

### كيف تستخدم وكلاء البرمجة لبناء «بَنّاء» نفسه؟
اجعل Claude Code أو Cursor "فريقك": اكتب لكل مرحلة ملف `SPEC.md` واضحًا، واطلب من الوكيل خطة قبل التنفيذ، واطلب منه كتابة الاختبارات أولًا، وراجع كل PR بنفسك، **واسأله "لماذا؟" عن كل جزء لا تفهمه.** هكذا تتعلم وتبني في الوقت نفسه.
