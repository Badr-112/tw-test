# خارطة التعلم: 24 أسبوعًا من الصفر إلى مشروع منشور

> بافتراض 10 إلى 15 ساعة أسبوعيًا. **القاعدة: 30% مشاهدة وقراءة، و70% بناء.** استخدم Claude أو ChatGPT كمعلم خاص: اطلب منه أن يشرح لك كل سطر لا تفهمه، وألّا يعطيك الحل مباشرة في التمارين.

## المرحلة أ: الأساسيات (الأسابيع 1–6)

| الأسبوع | الموضوع | المصادر | التطبيق |
|---|---|---|---|
| 1 | الطرفية، والمجلدات، وتثبيت Python وVS Code | [The Missing Semester (MIT)](https://missing.csail.mit.edu/) · المحاضرتان 1 و2 | أنشئ مجلدات وملفات وشغّل أول سكربت |
| 2–3 | أساسيات Python: المتغيرات، والشروط، والحلقات، والدوال، والقوائم، والقواميس، والملفات، وJSON | [Python Tutorial الرسمي](https://docs.python.org/3/tutorial/) · [CS50P (Harvard، مجاني)](https://cs50.harvard.edu/python/) | 5 برامج صغيرة: حاسبة رواتب، ومنظّم ملفات، وقارئ CSV... |
| 4 | Git وGitHub | [Pro Git book](https://git-scm.com/book) (الفصول 1–3) · [GitHub Skills](https://skills.github.com/) | ارفع برامجك إلى GitHub |
| 5 | HTTP وAPIs وJSON، والمكتبات (pip وvenv) | [MDN — HTTP overview](https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview) | استدعِ API عام (طقس، أو عملات) من Python |
| 6 | **أول تطبيق ذكاء اصطناعي** | [Claude API docs](https://docs.claude.com/) · [Anthropic Courses (مجاني)](https://github.com/anthropics/courses) | شغّل `code/01_assistant.py` ثم عدّله: شخصية جديدة، وحفظ المحادثة في ملف |

## المرحلة ب: بناء أنظمة الذكاء الاصطناعي (الأسابيع 7–14)

| الأسبوع | الموضوع | التطبيق |
|---|---|---|
| 7 | هندسة التعليمات (Prompt Engineering) والمخرجات المنظمة | [Prompt engineering guide — Claude](https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview) · استخراج بيانات من 20 فاتورة إلى JSON |
| 8 | الأدوات والوكلاء | `code/02_agent_with_tools.py` + أضف أداتين جديدتين |
| 9–10 | RAG | `code/03_rag.py` على مستنداتك الحقيقية + مجموعة تقييم من 20 سؤالًا + جرّب تحسينين وقِس الفرق |
| 11 | FastAPI وقواعد البيانات (PostgreSQL وSQL أساسي) | [FastAPI tutorial](https://fastapi.tiangolo.com/tutorial/) · [SQLBolt](https://sqlbolt.com/) · حوّل المساعد إلى API |
| 12 | واجهة ويب (أساسيات HTML/CSS/JS ثم Next.js) **بمساعدة وكيل برمجي** | [MDN Learn Web Development](https://developer.mozilla.org/en-US/docs/Learn_web_development) · [Next.js Learn](https://nextjs.org/learn) |
| 13 | نموذج محلي + Hugging Face | Ollama + `code/05_local_ollama.py` · [Hugging Face LLM Course](https://huggingface.co/learn/llm-course) · قارن الجودة مع Claude على مهمتك |
| 14 | Docker والنشر | [Docker Get Started](https://docs.docker.com/get-started/) · انشر الـ API على Railway/Render أو VPS |

## المرحلة ج: الوكيل البرمجي ومشروعك (الأسابيع 15–24)

| الأسبوع | الموضوع | التطبيق |
|---|---|---|
| 15 | إتقان Claude Code/Cursor كمستخدم محترف: CLAUDE.md، والمهارات، وMCP، والوكلاء الفرعيون، وHooks | ابنِ تطبيق "الحضور والانصراف" كاملًا بالوكيل ← راجع كل سطر |
| 16 | `code/04_mini_coding_agent.py`: افهمه سطرًا سطرًا | أضف: أداة متصفح (Playwright)، وتشغيله داخل Docker، وحد ميزانية |
| 17 | التقييم (Evals) | 10 مهام برمجية تقييمية لوكيلك + سكربت يشغّلها ويحسب النسبة |
| 18–23 | **«بَنّاء»: المراحل 1 إلى 5 من خطة المحور الخامس** (بنسخة مختصرة) | كل أسبوعين مرحلة، مع عرضها على شخص آخر |
| 24 | الإطلاق | نشر + صفحة تعريف + 5 مستخدمين تجريبيين + قائمة التحسينات |

## مسار اختياري للتعمق النظري (بالتوازي أو بعد المشروع)
1. [3Blue1Brown — Neural Networks](https://www.3blue1brown.com/topics/neural-networks) (الحدس الرياضي)
2. [Andrej Karpathy — Neural Networks: Zero to Hero](https://karpathy.ai/zero-to-hero.html) (تبني GPT بيدك)
3. [fast.ai — Practical Deep Learning](https://course.fast.ai/)
4. [Stanford CS336 — Language Modeling from Scratch](https://stanford-cs336.github.io/)
5. درّب [nanoGPT](https://github.com/karpathy/nanoGPT) أو [nanochat](https://github.com/karpathy/nanochat) على GPU سحابي (من 20 إلى 100$)
6. Fine-tuning بـ [Unsloth](https://docs.unsloth.ai/) على Colab مجانًا لمهمة عربية

## مصادر للمتابعة المستمرة (المجال يتغير شهريًا)
- مدونات هندسية رسمية: [Anthropic Engineering](https://www.anthropic.com/engineering) · [OpenAI Cookbook](https://cookbook.openai.com/) · [Google AI for Developers](https://ai.google.dev/) · [Hugging Face Blog](https://huggingface.co/blog)
- ملاحظات تحرير المنتجات (Changelogs) للأدوات التي تستخدمها.
- [Simon Willison's Weblog](https://simonwillison.net/): تجارب عملية دقيقة وغير تسويقية.
- [Latent Space](https://www.latent.space/): هندسة الذكاء الاصطناعي.

## علامات أنك انتقلت من "مستخدم" إلى "بانٍ"
- [ ] تستطيع شرح ما يحدث في كل طلب API: الرموز، والسياق، والأدوات، والتكلفة.
- [ ] بنيت وكيلًا بأدواتك ونشرته ويستخدمه شخص غيرك.
- [ ] لديك مجموعة تقييم وتقيس بها قبل أي تغيير.
- [ ] تستطيع تبديل النموذج في نظامك بتغيير سطر إعدادات.
- [ ] تعرف أين يفشل نظامك ولماذا، ولديك خطة لذلك.
- [ ] تقرأ الكود الذي يكتبه الوكيل وتكتشف أخطاءه.
