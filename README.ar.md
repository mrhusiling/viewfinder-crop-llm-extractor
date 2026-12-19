[English](README.md) | [简体中文](README.zh-CN.md) | [العربية](README.ar.md)

<div dir="rtl">

# خوارزمية قص عدسة الكاميرا بالمصفوفة العكسية واستخراج JSON عبر Vision LLM

</div>

[![CI](https://github.com/mrhusiling/viewfinder-crop-llm-extractor/actions/workflows/ci.yml/badge.svg)](https://github.com/mrhusiling/viewfinder-crop-llm-extractor/actions/workflows/ci.yml)
[![Live Portfolio](https://img.shields.io/badge/Interactive_Portfolio-mrhusiling.github.io-059669?style=flat-square)](https://mrhusiling.github.io)
[![NDA Privacy](https://img.shields.io/badge/Privacy-NDA_Masked_(**)-0B132B?style=flat-square)](https://github.com/mrhusiling)

<div dir="rtl">

> **تحويل إحداثيات إطار التصوير `FILL_CENTER` بدقة عكسية إلى أبعاد حساس الكاميرا الأصلية مع هامش أمان مرن، وضغط الصور عبر EXIF ثم استخراج البيانات إلى Excel.**

---

## عرض التنفيذ الحي ومعاينة النتائج

</div>

![Live Execution Demo](assets/demo.gif)

<div dir="rtl">

### قبل المعالجة ← بعد المعالجة (مخرجات معتمدة)

</div>

![Before and After Preview](assets/preview.png)

<div dir="rtl">

> **ملاحظة الخصوصية (NDA):** تم إخفاء جميع أسماء الشركات والنطاقات والمعرفات التجريبية بالرمز `**`، ولا يحتوي المستودع على أي مفاتيح API أو روابط خاصة.

---

## لمن هذا الحل وما المشكلات التي يعالجها؟

| الفئة المستهدفة | المشكلة اليدوية | النتيجة المؤتمتة |
| :--- | :--- | :--- |
| **تطبيقات المسح الميداني والفواتير** | اختلاف نسبة شاشة المعاينة عن الحساس يؤدي إلى قص حواف النصوص عند الاعتماد على النسب المئوية | إسقاط عكسي دقيق لمقياس `FILL_CENTER` مع هامش أمان 7% |
| **مهندسو واجهات الرؤية الحاسوبية** | رفع الصور عالية الدقة يستهلك الرموز ويبطئ الاستجابة | ضبط اتجاه EXIF وتقليص الحجم إلى 1600 بكسل بكفاءة |
| **فرق العمليات والمحاسبة** | ردود النموذج تحتوي غالباً على علامات Markdown تفسد التحليل | تنظيف JSON الصارم وتصديره إلى جدول `.xlsx` منسق |

---

## المزايا ومخطط سير العمل

</div>

```mermaid
flowchart LR
    A["4:3 Camera Sensor + 9:16 UI Overlay"] --> B["FILL_CENTER Inverse Matrix + 7% Margin"]
    B --> C["EXIF Transpose + LANCZOS Max-1600px JPEG"]
    C --> D["Generic Vision LLM Endpoint (env LLM_API_KEY)"]
    D --> E["Strict JSON Fence Stripper + .xlsx / .csv"]
```

<div dir="rtl">

- **حساب عكسي دقيق لـ `FILL_CENTER`:** معالجة دوران الحساس 90/270 درجة وإزاحة المعاينة.
- **هامش أمان مرن 7% (بحد أدنى 28px):** يضمن عدم اقتطاع الحروف الطرفية.
- **خالٍ من المفاتيح المضمنة:** يعتمد على `LLM_API_KEY` مع محاكي محلي لاختبارات CI.
- **مخرجات Excel احترافية:** تنسيق عملات `$#,##0.00` وترميز `utf-8-sig`.

---

## مقتطف من الكود الأساسي

</div>

```python
scale = max(preview_width / float(rot_w), preview_height / float(rot_h))
offset_x = (rot_w * scale - preview_width) / 2.0
offset_y = (rot_h * scale - preview_height) / 2.0
raw_left = (norm_l * preview_width + offset_x) / scale
raw_right = (norm_r * preview_width + offset_x) / scale
```

<div dir="rtl">

---

## التشغيل السريع والاختبارات الآلية

</div>

```bash
pip install -r requirements.txt
python vision_extractor.py --output-dir out
python -m unittest discover -s tests -v
```

<div dir="rtl">

---

## هل ترغب في معاينة مجانية على بياناتك؟

أرسل 1–2 عينة عبر [mrhusiling.github.io](https://mrhusiling.github.io#estimator) أو البريد `mr.husiling@gmail.com` للحصول على **معاينة مجانية من 20 صفاً** قبل الطلب.

</div>
